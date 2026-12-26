# Level 3: Pre-functional checks

## L3-01 Input point-to-point

**Purpose:** Prove that each field signal reaches the right point in the controller.  
**Where:** Simulator

**Preconditions**

- All units disabled, no trips, supply healthy

**Steps**

1. For each unit, inject in turn: feeder open, drive fault, leak, sensor failure, dirty filter
2. After each injection, read the same point on all three units
3. Remove the signal and confirm it clears
4. Inject and remove the fire stop

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | 15 of 15 unit signals change on the intended unit only | | | |
| A2 | 15 of 15 signals return to normal | | | |
| A3 | Fire stop is received by all three units | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L3-02 Output stroke test in manual

**Purpose:** Prove fan and valve travel over the full range.  
**Where:** Simulator

**Preconditions**

- All units disabled, no trips, supply healthy

**Steps**

1. For each unit alone, select manual
2. Command the fan to 40, 70 and 100 %
3. Command the valve to 0, 50 and 100 %
4. Compare the actual position after each step

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Fan actual speed within ±2 % of command at every step | | | |
| A2 | Valve actual position within ±2 % at every step | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L3-03 Fan failure trip

**Purpose:** Prove the airflow supervision on each unit.  
**Where:** Simulator

**Preconditions**

- All units disabled, no trips, supply healthy

**Steps**

1. For each unit alone, seize the fan and enable the unit
2. Time the trip from the fan command
3. Free the fan and confirm that the unit stays tripped
4. Reset and confirm that it starts

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Trip 10 s after the fan command, ±0.5 s, on 3 of 3 units | | | |
| A2 | Trip stays latched until reset on 3 of 3 units | | | |
| A3 | Unit runs after reset on 3 of 3 units | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L3-04 Drive fault and leak trips

**Purpose:** Prove that each fault stops the unit and closes the valve.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Inject a drive fault on unit 1
2. Remove it, reset, and wait for the unit to be available
3. Inject a leak on unit 2

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Drive fault trips unit 1 within 2 s | | | |
| A2 | Leak trips unit 2 within 3 s | | | |
| A3 | Unit 2 fan command off and valve command 0 % after the trip | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L3-05 Supply sensor failure

**Purpose:** Prove that the unit fails to full cooling.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Fail the unit 1 supply sensor
2. Observe for 2 min
3. Restore the sensor and observe for 10 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Sensor alarm within 3 s | | | |
| A2 | Valve command goes to 100 % and the unit keeps running | | | |
| A3 | Supply temperature within 22 ± 1 °C 10 min after the repair | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L3-06 Dirty filter and fire stop

**Purpose:** Prove the warning-only alarm and the site-wide stop.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Set unit 1 filter pressure drop to 300 Pa for 30 s
2. Inject the fire stop for 5 s, then remove it
3. Wait 60 s, then reset

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Filter alarm raised and unit 1 keeps running | | | |
| A2 | All fan commands off within 1 s of the fire stop | | | |
| A3 | No restart before the reset | | | |
| A4 | Two units running within 60 s of the reset | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________
