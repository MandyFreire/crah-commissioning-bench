# Level 4: Functional performance

## L4-01 Steady control at design load

**Purpose:** Prove stable temperature and pressure control.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Observe for 30 min without changes

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Supply temperature of duty units within 22 ± 1 °C | | | |
| A2 | Floor pressure within 12 ± 2 Pa | | | |
| A3 | Cold aisle within 18 to 27 °C | | | |
| A4 | Unit 3 stays on standby | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-02 Load step

**Purpose:** Prove the response to a sudden change in IT load.  
**Where:** Simulator

**Preconditions**

- 150 kW settled for 20 min, units 1 and 2 on duty

**Steps**

1. Raise the IT load to 300 kW in one step
2. Observe for 20 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Cold aisle never above 27 °C | | | |
| A2 | Supply temperature back within 22 ± 1 °C within 10 min and stays there | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-03 Duty unit failure

**Purpose:** Prove N+1: the standby unit takes over without operator action.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Seize the unit 1 fan
2. Observe for 15 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Unit 3 running within 30 s of the failure | | | |
| A2 | Cold aisle never above 27 °C | | | |
| A3 | Redundancy alarm raised | | | |
| A4 | Floor pressure within 12 ± 2 Pa at the end | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-04 Lead rotation

**Purpose:** Prove that the planned changeover does not disturb the room.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Send one rotation command
2. Observe for 15 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Units 2 and 3 on duty, unit 1 on standby | | | |
| A2 | Cold aisle never above 27 °C | | | |
| A3 | No trips | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-05 Valve stuck closed

**Purpose:** Prove that a hidden loss of cooling is detected and compensated.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Disable unit 1 until its valve closes
2. Block the valve and enable the unit again
3. Observe for 20 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | High supply temperature alarm on unit 1 within 5 min of its restart | | | |
| A2 | Third unit started by the group | | | |
| A3 | Cold aisle at or below 27 °C at the end | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-06 Supply dip of 0.5 s

**Purpose:** Prove that short dips are ridden through.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Open all three unit feeders for 0.5 s
2. Observe for 5 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | No unit declares power loss | | | |
| A2 | No trips | | | |
| A3 | Both duty fans back above 40 % within 15 s | | | |
| A4 | Cold aisle never above 27 °C | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-07 Loss of one unit feeder

**Purpose:** Prove cover and automatic return after a local power loss.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Open the unit 1 feeder for 60 s
2. Close it and observe for 15 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Unit 3 running within 30 s of the loss | | | |
| A2 | Unit 1 running within 30 s of supply return, without reset | | | |
| A3 | No trips | | | |
| A4 | Cold aisle never above 27 °C | | | |
| A5 | Back to two duty units after the recovery period | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-08 Trip memory through a power loss

**Purpose:** Prove that a power cycle cannot clear a safety trip.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Inject a leak on unit 1, then remove it without a reset
2. Open all feeders for 30 s and restart the controller
3. Close the feeders and observe for 2 min
4. Reset

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Unit 1 still tripped on leak after the restart | | | |
| A2 | Units 2 and 3 running | | | |
| A3 | Unit 1 available again after the reset | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L4-09 Chilled water failure

**Purpose:** Prove that losing cooling on every unit does not stop the group.  
**Where:** Simulator

**Preconditions**

- Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby

**Steps**

1. Fail the chiller with the chilled water already at 22 °C
2. Observe for 20 min

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | High supply temperature alarm on both duty units | | | |
| A2 | Never fewer than two units running after the alarms | | | |
| A3 | All three units running at the end | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________
