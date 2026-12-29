# CRAH commissioning bench: levels 1 to 5

**Primeira vez por aqui?** Comece pelo [COMECE_AQUI.md](COMECE_AQUI.md). Em 10 minutos, só com Python, você derruba a energia de um data center simulado e vê o que acontece. *(First time here? This step-by-step guide is in Portuguese.)*

Commissioning scripts for a group of three data centre CRAHs, run against real PLC code and a simulated data hall. The main case is a loss of utility power: fans stop, the generator starts, the units restart in sequence and the room must stay within limits.

![Cold aisle and fan speed during a utility loss](results/run-02/L5-01.png)

## Results

| | Scripts |
|---|---|
| Passed | 21 |
| Failed, open | 1 |
| Not executed, need real equipment | 6 |

- **Utility loss with a 10 s generator start:** the cold aisle peaked at 26.2 °C and all three units were running 17 s after supply return.
- **Same event with one failed CRAH:** peak of 27.4 °C, against an event limit of 32 °C.
- **CODESYS check:** the same code built with 0 errors and 0 warnings, and the utility loss gave the same peak of 26.2 °C. See the [CODESYS record](results/codesys-run-01.md).
- **Defect found and corrected:** a unit with a stuck valve kept heating the cold aisle.
- **Open issue:** with a 45 s generator start the aisle reaches 32.8 °C. This needs a design decision, not a code change.

See the [full report](results/run-02/report.md), the [first run](results/run-01/report.md) and the [issue log](docs/03-issue-log.md).

## Contents

| Folder | Content |
|---|---|
| `docs/` | [Sequence of operation](docs/01-sequence-of-operation.md), [level definitions](docs/02-commissioning-levels.md), issue log |
| `scripts/` | Blank scripts to fill in on site, one file per level |
| `plc/` | Control logic and plant model in IEC 61131-3 Structured Text |
| `sim/` | Runtime for the Structured Text and an operator screen with fault buttons |
| `tests/` | Executable version of the scripts |
| `results/` | Evidence of each run |
| `codesys/` | Script that imports the code into CODESYS |

## Run it

Python 3.10 or later. The tests need `matplotlib` for the charts. The operator screen needs nothing else.

```
pip install matplotlib
python tests/run_all.py my-run
python sim/hmi.py
```

To use CODESYS, open a project and execute `codesys/import_st.py`. If the project has no `PLC_PRG`, as in Altus MasterTool, add `PRG_PLANT` and `PRG_CRAH` to the main task in that order. Set the task to 100 ms.

![Operator screen during a utility loss](docs/img/operator-screen.png)

## Limits

- The full set of scripts ran in the small Structured Text runtime in `sim/`. In CODESYS, **only the utility loss script (L5-01) was run**, in simulation mode.
- The CODESYS check used Altus MasterTool, an OEM version. A standard CODESYS installation and a physical PLC were not tested.
- The plant is a simplified heat balance with assumed values. It is good for testing control logic and sequences, not for sizing equipment.
- Tests ran automatically and were not witnessed. Factory and site checks are marked as not executed.
