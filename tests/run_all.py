"""Run the executable scripts and write the evidence.

    python tests/run_all.py run-02           all tests, evidence in results/run-02
    python tests/run_all.py run-02 L4-05     only the named tests, printed and not saved
    python tests/run_all.py --scripts        only rewrite the blank scripts in scripts/
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import level_tests  # noqa: E402,F401
from bench import TESTS, Bench  # noqa: E402

LEVELS = {1: "Factory acceptance", 2: "Delivery and installation", 3: "Pre-functional checks",
          4: "Functional performance", 5: "Integrated systems test"}


def execute(id):
    t = next(t for t in TESTS if t["id"] == id)
    b = Bench()
    t["run"](b)
    if set(b.results) != set(t["accept"]):
        raise RuntimeError(f"{id}: criteria and checks do not match")
    return id, b.results, b.trend if t["trend"] else None


def verdict(res):
    return "PASS" if all(ok for _, ok in res.values()) else "FAIL"


def write_scripts():
    for n, name in LEVELS.items():
        out = [f"# Level {n}: {name}", ""]
        for t in (t for t in TESTS if t["id"].startswith(f"L{n}")):
            where = "Simulator" if t["run"] else "Site or factory only, not executable in the simulator"
            out += [f"## {t['id']} {t['title']}", "", f"**Purpose:** {t['purpose']}  ", f"**Where:** {where}", "",
                    "**Preconditions**", "", *[f"- {p}" for p in t["pre"]], "",
                    "**Steps**", "", *[f"{i}. {s}" for i, s in enumerate(t["steps"], 1)], "",
                    "| # | Acceptance criterion | Measured | Pass / Fail | Evidence |", "|---|---|---|---|---|"]
            acc = t["accept"].items() if isinstance(t["accept"], dict) else ((f"A{i}", a) for i, a in enumerate(t["accept"], 1))
            out += [f"| {k} | {a} | | | |" for k, a in acc]
            out += ["", "Tested by: ____________  Witnessed by: ____________  Date: ____________", ""]
        (ROOT / "scripts" / f"level-{n}.md").write_text("\n".join(out))


def chart(id, title, trend, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#b5b5b5", "text.color": "#191919", "axes.labelcolor": "#666666",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    rows = [r for r in trend if -60 <= r[0] <= 600]
    x = [r[0] for r in rows]
    fig, (a, f) = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, height_ratios=[1.15, 1])
    a.plot(x, [r[1] for r in rows], color="#257de0", lw=2)
    top = max(33.5, max(r[1] for r in rows) + 1)
    for lim, text in ((27, "27 °C normal limit"), (32, "32 °C event limit")):
        a.axhline(lim, color="#666666", lw=0.9, ls=(0, (4, 3)))
        a.text(600, lim + (top - 20) * 0.015, text, ha="right", va="bottom", color="#666666")
    a.set_ylim(20, top)
    a.set_title("Cold aisle temperature, °C", loc="left", fontsize=9, color="#666666")
    for i, c, ls in ((1, "#257de0", "-"), (2, "#f47230", (0, (5, 2))), (3, "#00b894", "-")):
        f.plot(x, [r[1 + i] for r in rows], color=c, lw=2, ls=ls, label=f"CRAH-{i}")
    f.set_ylim(0, 105)
    f.set_title("Fan speed, %", loc="left", fontsize=9, color="#666666")
    f.legend(ncol=3, frameon=False, loc="lower right", bbox_to_anchor=(1, 1.0), borderaxespad=0)
    f.set_xlabel("Seconds from the start of the event")
    down = [r[0] for r in rows if r[5] == 0]
    for ax in (a, f):
        ax.grid(axis="y", color="#e6e6e6", lw=0.7)
        ax.set_axisbelow(True)
        if down:
            ax.axvspan(min(down) - 1, max(down), color="#efefef", lw=0)
    if len(down) > 5:
        a.text(max(down) + 5, 20.4, "Shaded: no supply", color="#666666", va="bottom")
    a.set_xlim(-60, 600)
    fig.suptitle(f"{id} {title}", x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    write_scripts()
    if sys.argv[1:] == ["--scripts"]:
        return
    run, only = sys.argv[1], sys.argv[2:]
    ids = [t["id"] for t in TESTS if t["run"] and (not only or t["id"] in only)]
    with ProcessPoolExecutor() as pool:
        done = {id: (res, trend) for id, res, trend in pool.map(execute, ids)}
    for id, (res, _) in done.items():
        print(id, verdict(res), *(f"\n    {k} FAIL {m}" for k, (m, ok) in res.items() if not ok))
    if only:
        return
    out = ROOT / "results" / run
    out.mkdir(parents=True, exist_ok=True)
    passed = sum(verdict(r) == "PASS" for r, _ in done.values())
    manual = [t for t in TESTS if not t["run"]]
    md = [f"# Test report: {run}", "",
          "Executed automatically by `tests/run_all.py` against the PLC source in `plc/` and the simulated plant. "
          "Not witnessed, and not run on physical equipment or in the CODESYS runtime.", "",
          f"**{passed} of {len(done)} executed scripts passed, {len(done) - passed} failed, {len(manual)} not executed.**", "",
          "| Script | Title | Result |", "|---|---|---|"]
    md += [f"| {t['id']} | {t['title']} | {verdict(done[t['id']][0]) if t['run'] else 'NOT EXECUTED'} |" for t in TESTS]
    md += ["", "Scripts marked NOT EXECUTED need a factory, a delivered unit or a site.", ""]
    for t in TESTS:
        if not t["run"]:
            continue
        res, trend = done[t["id"]]
        md += [f"## {t['id']} {t['title']}: {verdict(res)}", "", "| # | Criterion | Measured | Result |", "|---|---|---|---|"]
        md += [f"| {k} | {a} | {res[k][0]} | {'PASS' if res[k][1] else 'FAIL'} |" for k, a in t["accept"].items()]
        md.append("")
        if trend:
            chart(t["id"], t["title"], trend, out / f"{t['id']}.png")
            md += [f"![{t['id']} trend]({t['id']}.png)", ""]
    (out / "report.md").write_text("\n".join(md))
    (out / "results.json").write_text(json.dumps({k: r for k, (r, _) in done.items()}, indent=1, ensure_ascii=False))
    print(f"{passed} of {len(done)} passed")


if __name__ == "__main__":
    main()
