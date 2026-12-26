# Test report: run-02

Executed automatically by `tests/run_all.py` against the PLC source in `plc/` and the simulated plant. Not witnessed, and not run on physical equipment or in the CODESYS runtime.

**21 of 22 executed scripts passed, 1 failed, 6 not executed.**

| Script | Title | Result |
|---|---|---|
| L1-01 | Nameplate and submittal check | NOT EXECUTED |
| L1-02 | Coil capacity and airflow | NOT EXECUTED |
| L1-03 | Electrical safety | NOT EXECUTED |
| L1-04 | Controller safe state at power-up | PASS |
| L1-05 | Controller timers | PASS |
| L2-01 | Delivery inspection | NOT EXECUTED |
| L2-02 | Mechanical installation | NOT EXECUTED |
| L2-03 | Electrical installation | NOT EXECUTED |
| L3-01 | Input point-to-point | PASS |
| L3-02 | Output stroke test in manual | PASS |
| L3-03 | Fan failure trip | PASS |
| L3-04 | Drive fault and leak trips | PASS |
| L3-05 | Supply sensor failure | PASS |
| L3-06 | Dirty filter and fire stop | PASS |
| L4-01 | Steady control at design load | PASS |
| L4-02 | Load step | PASS |
| L4-03 | Duty unit failure | PASS |
| L4-04 | Lead rotation | PASS |
| L4-05 | Valve stuck closed | PASS |
| L4-06 | Supply dip of 0.5 s | PASS |
| L4-07 | Loss of one unit feeder | PASS |
| L4-08 | Trip memory through a power loss | PASS |
| L4-09 | Chilled water failure | PASS |
| L5-01 | Utility loss with generator start | PASS |
| L5-02 | Return to utility | PASS |
| L5-03 | Utility loss with a failed CRAH | PASS |
| L5-04 | Utility loss with a slow generator | FAIL |
| L5-05 | Utility loss without generator | PASS |

Scripts marked NOT EXECUTED need a factory, a delivered unit or a site.

## L1-04 Controller safe state at power-up: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | No fan command at any time | none seen | PASS |
| A2 | Valve commands stay at 0 % | max 0.0 % | PASS |

## L1-05 Controller timers: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Power loss declared after 1.0 s, +0.3 s / -0 s | 1.1 s | PASS |
| A2 | Restart permitted 5.0 s after supply return, ±0.3 s | 5.1 s | PASS |
| A3 | Leak trip after 2.0 s, +0.3 s / -0 s | 2.1 s | PASS |

## L3-01 Input point-to-point: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | 15 of 15 unit signals change on the intended unit only | 15 of 15 | PASS |
| A2 | 15 of 15 signals return to normal | 15 of 15 | PASS |
| A3 | Fire stop is received by all three units | 3 of 3 | PASS |

## L3-02 Output stroke test in manual: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Fan actual speed within ±2 % of command at every step | worst error 0.00 % | PASS |
| A2 | Valve actual position within ±2 % at every step | worst error 0.00 % | PASS |

## L3-03 Fan failure trip: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Trip 10 s after the fan command, ±0.5 s, on 3 of 3 units | 10.1 s, 10.1 s, 10.1 s | PASS |
| A2 | Trip stays latched until reset on 3 of 3 units | 3 of 3 | PASS |
| A3 | Unit runs after reset on 3 of 3 units | 3 of 3 | PASS |

## L3-04 Drive fault and leak trips: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Drive fault trips unit 1 within 2 s | 1.1 s | PASS |
| A2 | Leak trips unit 2 within 3 s | 2.1 s | PASS |
| A3 | Unit 2 fan command off and valve command 0 % after the trip | fan False, valve 0 % | PASS |

## L3-05 Supply sensor failure: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Sensor alarm within 3 s | 2.1 s | PASS |
| A2 | Valve command goes to 100 % and the unit keeps running | valve 100 %, state 3 | PASS |
| A3 | Supply temperature within 22 ± 1 °C 10 min after the repair | 22.0 °C | PASS |

## L3-06 Dirty filter and fire stop: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Filter alarm raised and unit 1 keeps running | alarm True, state 3 | PASS |
| A2 | All fan commands off within 1 s of the fire stop | 0.1 s | PASS |
| A3 | No restart before the reset | states [9, 9, 9] | PASS |
| A4 | Two units running within 60 s of the reset | 1.4 s | PASS |

## L4-01 Steady control at design load: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Supply temperature of duty units within 22 ± 1 °C | 22.0 to 22.0 °C | PASS |
| A2 | Floor pressure within 12 ± 2 Pa | 12.0 to 12.0 Pa | PASS |
| A3 | Cold aisle within 18 to 27 °C | 22.0 to 22.0 °C | PASS |
| A4 | Unit 3 stays on standby | states seen [1] | PASS |

## L4-02 Load step: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Cold aisle never above 27 °C | peak 23.5 °C | PASS |
| A2 | Supply temperature back within 22 ± 1 °C within 10 min and stays there | last outside at 173 s | PASS |

![L4-02 trend](L4-02.png)

## L4-03 Duty unit failure: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Unit 3 running within 30 s of the failure | 20.7 s | PASS |
| A2 | Cold aisle never above 27 °C | peak 24.7 °C | PASS |
| A3 | Redundancy alarm raised | True | PASS |
| A4 | Floor pressure within 12 ± 2 Pa at the end | 12.0 Pa | PASS |

![L4-03 trend](L4-03.png)

## L4-04 Lead rotation: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Units 2 and 3 on duty, unit 1 on standby | states [1, 3, 3] | PASS |
| A2 | Cold aisle never above 27 °C | peak 23.8 °C | PASS |
| A3 | No trips | states [1, 3, 3] | PASS |

## L4-05 Valve stuck closed: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | High supply temperature alarm on unit 1 within 5 min of its restart | 125.7 s | PASS |
| A2 | Third unit started by the group | 81.9 s | PASS |
| A3 | Cold aisle at or below 27 °C at the end | 22.0 °C | PASS |

![L4-05 trend](L4-05.png)

## L4-06 Supply dip of 0.5 s: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | No unit declares power loss | states seen [1, 3] | PASS |
| A2 | No trips | states seen [1, 3] | PASS |
| A3 | Both duty fans back above 40 % within 15 s | last below 40 % at 0.0 s | PASS |
| A4 | Cold aisle never above 27 °C | peak 22.5 °C | PASS |

![L4-06 trend](L4-06.png)

## L4-07 Loss of one unit feeder: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Unit 3 running within 30 s of the loss | 3.3 s | PASS |
| A2 | Unit 1 running within 30 s of supply return, without reset | 7.3 s | PASS |
| A3 | No trips | states seen [1, 2, 3, 4] | PASS |
| A4 | Cold aisle never above 27 °C | peak 23.8 °C | PASS |
| A5 | Back to two duty units after the recovery period | states [3, 3, 1] | PASS |

![L4-07 trend](L4-07.png)

## L4-08 Trip memory through a power loss: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Unit 1 still tripped on leak after the restart | state 9, leak trip True | PASS |
| A2 | Units 2 and 3 running | states [9, 3, 3] | PASS |
| A3 | Unit 1 available again after the reset | True | PASS |

## L4-09 Chilled water failure: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | High supply temperature alarm on both duty units | alarms on units [1, 2, 3] | PASS |
| A2 | Never fewer than two units running after the alarms | minimum 2 | PASS |
| A3 | All three units running at the end | states [3, 3, 3] | PASS |

## L5-01 Utility loss with generator start: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Bus back on generator within 15 s | 10.1 s | PASS |
| A2 | All three units running within 30 s of bus return | 17.2 s | PASS |
| A3 | Fan starts at least 4 s apart | gaps [5.0, 5.0] s | PASS |
| A4 | Cold aisle peak at or below 32 °C | peak 26.2 °C | PASS |
| A5 | Cold aisle at or below 27 °C no later than 5 min after the loss | never above 27 °C | PASS |
| A6 | No trips and no reset needed | states seen [1, 2, 3, 4, 5] | PASS |
| A7 | Chilled water supply never above 18 °C while the chiller restarts | peak 15.7 °C | PASS |

![L5-01 trend](L5-01.png)

## L5-02 Return to utility: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Bus back on utility | source 1 | PASS |
| A2 | No unit declares power loss on the retransfer | states seen [1, 3] | PASS |
| A3 | No trips | states seen [1, 3] | PASS |
| A4 | Cold aisle never above 27 °C | peak 22.4 °C | PASS |
| A5 | Chiller running again at the end | True | PASS |
| A6 | Group back to two duty units at the end | states [3, 3, 1] | PASS |

![L5-02 trend](L5-02.png)

## L5-03 Utility loss with a failed CRAH: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Unit 1 trips on fan failure | state 9 | PASS |
| A2 | Units 2 and 3 running within 30 s of bus return | 17.2 s | PASS |
| A3 | Cold aisle peak at or below 32 °C | peak 27.4 °C | PASS |
| A4 | Cold aisle at or below 27 °C no later than 5 min after the loss | last above 27 °C at 38 s | PASS |

![L5-03 trend](L5-03.png)

## L5-04 Utility loss with a slow generator: FAIL

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | All units restart without a reset | states [3, 3, 1] | PASS |
| A2 | Cold aisle peak at or below 32 °C | peak 32.8 °C | FAIL |
| A3 | Cold aisle at or below 27 °C no later than 5 min after the loss | last above 27 °C at 92 s | PASS |

![L5-04 trend](L5-04.png)

## L5-05 Utility loss without generator: PASS

| # | Criterion | Measured | Result |
|---|---|---|---|
| A1 | Time to 32 °C is recorded for the emergency procedure | 27 °C at 24.6 s, 32 °C at 49.7 s | PASS |
| A2 | All units restart without a reset | states seen [1, 2, 3, 4, 5] | PASS |
| A3 | Cold aisle at or below 27 °C no later than 5 min after supply return | last above 27 °C 74 s after return, peak 45.3 °C | PASS |

![L5-05 trend](L5-05.png)
