"""Test bench: drives the simulated plant and records evidence."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "sim"))
from st_runtime import Machine  # noqa: E402

UNITS = (1, 2, 3)
TESTS = []


def test(id, title, purpose, pre, steps, accept, trend=False):
    """Register an executable test. `accept` is fixed here, before the run."""
    def wrap(fn):
        TESTS.append(dict(id=id, title=title, purpose=purpose, pre=pre, steps=steps,
                          accept=accept, trend=trend, run=fn))
        return fn
    return wrap


def physical(id, title, purpose, steps, accept):
    """Register a script that needs real equipment. It is never given a result."""
    TESTS.append(dict(id=id, title=title, purpose=purpose, pre=["Physical unit available"],
                      steps=steps, accept=accept, trend=False, run=None))


class Bench:
    def __init__(self):
        self.m = Machine()
        self.io, self.sim = self.m.io, self.m.sim
        self.trend, self.results, self.events = [], {}, []
        self.t0 = 0.0

    # -- reading ---------------------------------------------------------
    @property
    def t(self):
        return self.m.t - self.t0

    def unit(self, i):
        return self.m.ctrl.fbUnit[i]

    @property
    def group(self):
        return self.m.ctrl.fbGroup

    def states(self):
        return [self.unit(i).iState for i in UNITS]

    # -- driving ---------------------------------------------------------
    def run(self, seconds, each=None):
        for _ in range(round(seconds * 10)):
            self.m.scan()
            if round(self.m.t * 10) % 10 == 0:
                self.trend.append((self.t, self.sim.rColdAisle, *self.sim.arFanActual, self.sim.iSource,
                                   self.sim.rChwSupply, self.io.rFloorPressure))
            if each:
                each()

    def until(self, cond, timeout):
        """Seconds until cond() is true, or None on timeout."""
        start = self.m.t
        while self.m.t - start < timeout:
            if cond():
                return round(self.m.t - start, 1)
            self.run(0.1)
        return None

    def pulse(self, obj, name):
        setattr(obj, name, True)
        self.run(0.5)
        setattr(obj, name, False)
        self.run(0.5)

    def settle(self, seconds=1200):
        """Normal operation: 300 kW, units 1 and 2 on duty, unit 3 standby."""
        for i in UNITS:
            self.io.axEnable[i] = True
        self.run(seconds)
        self.mark()

    def mark(self):
        """Start of the recorded part of the test."""
        self.t0 = self.m.t
        self.trend = [r for r in self.trend[-60:]]
        self.trend = [(r[0] - self.trend[-1][0], *r[1:]) for r in self.trend] if self.trend else []

    # -- evidence --------------------------------------------------------
    def check(self, key, measured, ok):
        if key in self.results:
            raise ValueError(f"{key} checked twice")
        self.results[key] = (str(measured), bool(ok))


def fmt(seconds):
    return "not reached" if seconds is None else f"{seconds:.1f} s"
