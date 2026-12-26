"""Small runtime for the Structured Text subset used in plc/.

It translates each .st file to Python and runs it scan by scan, so the tests
exercise the PLC source itself. It is not a certified compiler: REAL is 64-bit
here, types are not checked and only the syntax used in this project is accepted.
"""
import re
from pathlib import Path

TOKEN = re.compile(r"""
    (?P<time>T\#[\d.]+(?:MS|S|M|H)) | (?P<num>\d+\.\d+|\d+(?!\.\d)) |
    (?P<id>[A-Za-z_]\w*) | (?P<op>:=|<>|<=|>=|\.\.|[-+*/()\[\],;:.<>=])
""", re.X | re.I)
KEY = {"AND", "OR", "NOT", "MOD", "TRUE", "FALSE", "IF", "THEN", "ELSIF", "ELSE", "END_IF",
       "FOR", "TO", "DO", "END_FOR", "CASE", "OF", "END_CASE"}
ZERO = {"BOOL": "False", "INT": "0", "DINT": "0", "REAL": "0.0", "TIME": "0"}
UNIT = {"MS": 1, "S": 1000, "M": 60000, "H": 3600000}


def tokens(text):
    text = re.sub(r"\(\*.*?\*\)", " ", text, flags=re.S)
    out, pos = [], 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = TOKEN.match(text, pos)
        if not m:
            raise SyntaxError(f"unexpected text: {text[pos:pos + 30]!r}")
        value = m.group()
        kind = m.lastgroup
        if kind == "id" and value.upper() in KEY:
            kind, value = "key", value.upper()
        out.append((kind, value))
        pos = m.end()
    return out + [("end", "")]


class Array(list):
    """One-based array."""
    def __getitem__(self, i):
        self.check(i)
        return list.__getitem__(self, i - 1)

    def __setitem__(self, i, v):
        self.check(i)
        list.__setitem__(self, i - 1, v)

    def check(self, i):
        if not 1 <= i <= len(self):
            raise IndexError(f"array index {i} outside 1..{len(self)}")


class Clock:
    ms = 0


class TON:
    def __init__(self):
        self.IN, self.PT, self.Q, self.ET, self._start = False, 0, False, 0, None

    def __call__(self, **kw):
        self.__dict__.update(kw)
        if not self.IN:
            self._start, self.ET, self.Q = None, 0, False
            return
        if self._start is None:
            self._start = Clock.ms
        self.ET = min(Clock.ms - self._start, self.PT)
        self.Q = self.ET >= self.PT


class TOF:
    def __init__(self):
        self.IN, self.PT, self.Q, self.ET, self._start = False, 0, False, 0, None

    def __call__(self, **kw):
        self.__dict__.update(kw)
        if self.IN:
            self._start, self.ET, self.Q = None, 0, True
        elif self.Q:
            if self._start is None:
                self._start = Clock.ms
            self.ET = min(Clock.ms - self._start, self.PT)
            self.Q = self.ET < self.PT


class R_TRIG:
    def __init__(self):
        self.CLK, self.Q, self._last = False, False, False

    def __call__(self, **kw):
        self.__dict__.update(kw)
        self.Q, self._last = self.CLK and not self._last, self.CLK


FUNCS = {"LIMIT": lambda lo, x, hi: max(lo, min(x, hi)), "MIN": min, "MAX": max, "ABS": abs,
         "SEL": lambda g, a, b: b if g else a, "INT_TO_TIME": int, "REAL_TO_TIME": round}


class Parser:
    """Recursive descent parser that emits Python source."""

    def __init__(self, toks, names, globals_, consts=()):
        self.t, self.p, self.names, self.globals, self.consts = toks, 0, names, globals_, consts
        self.lines, self.depth = [], 2

    def peek(self):
        return self.t[self.p][1]

    def next(self):
        self.p += 1
        return self.t[self.p - 1]

    def accept(self, v):
        if self.peek() == v:
            self.p += 1
            return True
        return False

    def expect(self, v):
        if not self.accept(v):
            raise SyntaxError(f"expected {v!r}, found {self.peek()!r}")

    def emit(self, s):
        self.lines.append("    " * self.depth + s)

    def block(self, *ends):
        self.depth += 1
        self.emit("pass")
        while self.peek() not in ends:
            if self.t[self.p][0] == "end":
                raise SyntaxError(f"missing {ends}")
            self.statement()
        self.depth -= 1

    def statement(self):
        if self.accept(";"):
            return
        if self.accept("IF"):
            word = "if"
            while True:
                cond = self.expr()
                self.expect("THEN")
                self.emit(f"{word} {cond}:")
                self.block("ELSIF", "ELSE", "END_IF")
                if self.accept("ELSIF"):
                    word = "elif"
                    continue
                if self.accept("ELSE"):
                    self.emit("else:")
                    self.block("END_IF")
                self.expect("END_IF")
                return
        if self.accept("FOR"):
            var = self.ref()
            self.expect(":=")
            start = self.expr()
            self.expect("TO")
            stop = self.expr()
            self.expect("DO")
            self.emit(f"for {var} in range({start}, {stop} + 1):")
            self.block("END_FOR")
            self.expect("END_FOR")
            return
        if self.accept("CASE"):
            sel = self.expr()
            self.expect("OF")
            self.emit(f"_sel = {sel}")
            word = "if"
            while not self.accept("END_CASE"):
                label = self.next()[1]
                self.expect(":")
                self.emit(f"{word} _sel == {label}:")
                word = "elif"
                self.depth += 1
                self.emit("pass")
                while self.peek() != "END_CASE" and not (self.t[self.p][0] == "num" and self.t[self.p + 1][1] == ":"):
                    self.statement()
                self.depth -= 1
            return
        target = self.ref()
        if self.accept("("):
            args = []
            while not self.accept(")"):
                name = self.next()[1]
                self.expect(":=")
                args.append(f"{name}={self.expr()}")
                self.accept(",")
            self.emit(f"{target}({', '.join(args)})")
        else:
            if target.removeprefix("self.") in self.consts:
                raise SyntaxError(f"assignment to constant {target}")
            self.expect(":=")
            self.emit(f"{target} = {self.expr()}")
        self.expect(";")

    def ref(self):
        name = self.next()[1]
        if name in self.names:
            out = f"self.{name}"
        elif name in self.globals:
            out = name
        else:
            raise NameError(f"undeclared identifier {name}")
        while True:
            if self.accept("["):
                out += f"[{self.expr()}]"
                self.expect("]")
            elif self.accept("."):
                out += "." + self.next()[1]
            else:
                return out

    LEVELS = [("OR",), ("AND",), ("=", "<>"), ("<", ">", "<=", ">="), ("+", "-"), ("*", "/", "MOD")]
    PY = {"OR": "or", "AND": "and", "=": "==", "<>": "!=", "MOD": "%"}

    def expr(self, level=0):
        if level == len(self.LEVELS):
            return self.unary()
        left = self.expr(level + 1)
        while self.peek() in self.LEVELS[level]:
            op = self.next()[1]
            left = f"({left} {self.PY.get(op, op)} {self.expr(level + 1)})"
        return left

    def unary(self):
        if self.accept("NOT"):
            return f"(not {self.unary()})"
        if self.accept("-"):
            return f"(-{self.unary()})"
        if self.accept("("):
            e = self.expr()
            self.expect(")")
            return f"({e})"
        kind, value = self.t[self.p]
        if kind == "num":
            self.p += 1
            return value
        if kind == "time":
            self.p += 1
            m = re.fullmatch(r"T#([\d.]+)(MS|S|M|H)", value, re.I)
            return str(round(float(m[1]) * UNIT[m[2].upper()]))
        if value in ("TRUE", "FALSE"):
            self.p += 1
            return value.capitalize()
        if value in FUNCS:
            self.p += 1
            self.expect("(")
            args = [self.expr()]
            while self.accept(","):
                args.append(self.expr())
            self.expect(")")
            return f"{value}({', '.join(args)})"
        return self.ref()


VAR = re.compile(r"(\w+)\s*:\s*(?:ARRAY\s*\[1\.\.(\d+)\]\s*OF\s+)?(\w+)\s*(?::=\s*(.+?))?\s*;", re.S)


def compile_unit(path, space, globals_):
    text = re.sub(r"\(\*.*?\*\)", " ", Path(path).read_text(), flags=re.S)
    head = re.match(r"\s*(FUNCTION_BLOCK|PROGRAM)\s+(\w+)", text)
    name = head[2] if head else Path(path).stem
    cut = text.rindex("END_VAR") + len("END_VAR")
    init, names, consts, retain = [], [], set(), []
    for kind, body in re.findall(r"\bVAR(\w*\s*(?:CONSTANT|RETAIN)?)\b(.*?)END_VAR", text[:cut], re.S):
        for var, size, typ, value in VAR.findall(body):
            if value.startswith("["):
                value = f"Array({value})"
            elif value:
                value = Parser(tokens(value), [], []).expr()
            else:
                one = ZERO.get(typ) or f"{typ}()"
                value = f"Array([{one} for _ in range({size})])" if size else one
            init.append(f"        self.{var} = {value}")
            names.append(var)
            if "CONSTANT" in kind:
                consts.add(var)
            if "RETAIN" in kind:
                retain.append(var)
    parser = Parser(tokens(text[cut:]), names, globals_, consts)
    while parser.t[parser.p][0] != "end":
        parser.statement()
    code = [f"class {name}:", f"    _retain = {retain}", "    def __init__(self):", *init,
            "    def __call__(self, **kw):", "        self.__dict__.update(kw)", *parser.lines]
    exec(compile("\n".join(code), str(path), "exec"), space)
    return name


class Machine:
    """Controller and plant, scanned every 100 ms."""
    STEP = 100

    def __init__(self, folder=Path(__file__).parent.parent / "plc"):
        Clock.ms = 0
        self.space = dict(FUNCS, Array=Array, TON=TON, TOF=TOF, R_TRIG=R_TRIG)
        for g in ("GVL_IO", "GVL_SIM"):
            compile_unit(folder / f"{g}.st", self.space, [])
            self.space[g] = self.space[g]()
        for u in ("FB_PI", "FB_CRAH", "FB_CRAH_Group", "PRG_CRAH", "PRG_PLANT"):
            compile_unit(folder / f"{u}.st", self.space, ["GVL_IO", "GVL_SIM"])
        self.io, self.sim = self.space["GVL_IO"], self.space["GVL_SIM"]
        self.plant, self.ctrl = self.space["PRG_PLANT"](), self.space["PRG_CRAH"]()

    @property
    def t(self):
        return Clock.ms / 1000

    def scan(self):
        Clock.ms += self.STEP
        self.plant()
        self.ctrl()

    def restart_controller(self):
        """Controller reboot: only VAR RETAIN values survive."""
        old, self.ctrl = self.ctrl, self.space["PRG_CRAH"]()
        pairs = [(old.fbGroup, self.ctrl.fbGroup)] + [(old.fbUnit[i], self.ctrl.fbUnit[i]) for i in (1, 2, 3)]
        for a, b in pairs:
            for v in a._retain:
                setattr(b, v, getattr(a, v))
