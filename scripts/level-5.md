# Level 5: Integrated systems test

## L5-01 Utility loss with generator start

**Purpose:** Prove the full chain: utility, generator, transfer, CRAHs, chilled water.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby
- Generator in auto, ready 10 s after the start signal

**Steps**

1. Open the utility supply
2. Do not touch the controls for 15 min
3. Record source, fan starts, chiller and cold aisle

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Bus back on generator within 15 s | | | |
| A2 | All three units running within 30 s of bus return | | | |
| A3 | Fan starts at least 4 s apart | | | |
| A4 | Cold aisle peak at or below 32 °C | | | |
| A5 | Cold aisle at or below 27 °C no later than 5 min after the loss | | | |
| A6 | No trips and no reset needed | | | |
| A7 | Chilled water supply never above 18 °C while the chiller restarts | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L5-02 Return to utility

**Purpose:** Prove that the retransfer break is ridden through.  
**Where:** Simulator

**Preconditions**

- Site on generator for 15 min after L5-01

**Steps**

1. Restore the utility
2. Wait for the open-transition retransfer (0.5 s break)
3. Observe for 20 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Bus back on utility | | | |
| A2 | No unit declares power loss on the retransfer | | | |
| A3 | No trips | | | |
| A4 | Cold aisle never above 27 °C | | | |
| A5 | Chiller running again at the end | | | |
| A6 | Group back to two duty units at the end | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L5-03 Utility loss with a failed CRAH

**Purpose:** Prove that N+1 holds when a unit fails to restart on generator.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Seize the unit 1 fan at the moment the utility is lost
2. Observe for 15 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Unit 1 trips on fan failure | | | |
| A2 | Units 2 and 3 running within 30 s of bus return | | | |
| A3 | Cold aisle peak at or below 32 °C | | | |
| A4 | Cold aisle at or below 27 °C no later than 5 min after the loss | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L5-04 Utility loss with a slow generator

**Purpose:** Find out whether the room survives a second start attempt.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby
- Generator ready only 45 s after the start signal

**Steps**

1. Open the utility supply
2. Observe for 15 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | All units restart without a reset | | | |
| A2 | Cold aisle peak at or below 32 °C | | | |
| A3 | Cold aisle at or below 27 °C no later than 5 min after the loss | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L5-05 Utility loss without generator

**Purpose:** Measure the time available before the room overheats.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby
- Generator inhibited

**Steps**

1. Open the utility supply
2. Record the time to 27 °C and to 32 °C
3. Restore the utility after 120 s and observe for 20 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Time to 32 °C is recorded for the emergency procedure | | | |
| A2 | All units restart without a reset | | | |
| A3 | Cold aisle at or below 27 °C no later than 5 min after supply return | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________
