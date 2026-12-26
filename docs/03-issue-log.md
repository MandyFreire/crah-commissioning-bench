# Issue log

| No. | Found in | Issue | Severity | Status |
|---|---|---|---|---|
| 1 | L4-05, run 01 | A unit with a stuck valve keeps blowing warm air into the cold aisle | High | Closed, run 02 |
| 2 | L5-04, runs 01 and 02 | Cold aisle exceeds 32 °C when the generator needs 45 s | High | **Open**, design decision |

## 1. Unit without cooling stays on duty

- **Observed:** the alarm was raised and the third unit started, but the cold aisle settled at 28.0 °C against a limit of 27 °C.
- **Cause:** the alarm had no effect on the duty selection. The faulty unit kept mixing hot return air into the supply.
- **Correction:** the alarm now marks the unit as degraded, and the group drops it while two healthy units remain.
- **Risk of the correction:** a chilled water failure would mark every unit. L4-09 was added to prove that the group keeps running in that case.
- **Retest:** run 02, L4-05 ended at 22.0 °C. The full set was repeated.

## 2. Slow generator start

- **Observed:** the cold aisle peaked at 32.8 °C. All units restarted without a reset and the aisle was back below 27 °C after 92 s.
- **Cause:** the CRAH fans are not on UPS, so the room has no airflow until the generator is ready. The control logic behaved as specified.
- **Limit found:** the peak was 31.9 °C with a 40 s start and 32.3 °C with 42 s.
- **Options:** put the CRAH fans on UPS, guarantee a generator start below 40 s, or accept a higher short-term limit with the IT owner.
- The criterion was not changed to make the test pass.
