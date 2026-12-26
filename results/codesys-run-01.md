# CODESYS check: run 01

Date: 26 December 2026. One script, L5-01, in simulation mode. No physical or networked PLC was used.

## Environment

| Item | Value |
|---|---|
| Tool | Altus MasterTool IEC XE 3.34.300.00, an OEM version of CODESYS 3.5.15.50 |
| Target | Altus NX3003, simulation mode |
| Task | MainTask at 100 ms, `PRG_PLANT` then `PRG_CRAH` |
| Source | `plc/*.st`, imported with `codesys/import_st.py`, no changes |

## Build

```
Compile complete -- 0 errors, 0 warnings
Build complete -- 0 errors, 0 warnings : ready for download
```

As a control, a copy with deliberate mistakes was built and gave three errors (C46, C18 and C32).

## L5-01 Utility loss with generator start

20 min of settling, then 15 min of recording at one reading per second. Times are accurate to about 1 s.

| Measure | CODESYS | Python runtime, run 02 | Limit |
|---|---|---|---|
| Cold aisle peak | 26.21 °C | 26.2 °C | 32 °C |
| Time without supply | 10 to 11 s | 10.1 s | 15 s |
| Supply return to three units running | about 17 s | 17.2 s | 30 s |
| Trips | None | None | None |

- The units restarted in the order 1, 2, 3.
- Unit 3 went back to standby 626 s after the loss, and the aisle ended at 21.9 °C.
- Two criteria of L5-01 were not evaluated here: the gap between fan starts and the chilled water temperature.

## Not executed

- The other scripts. They ran only in the Python runtime.
- A standard CODESYS installation with CODESYS Control Win.
- Any physical PLC.
