# Level 1: Factory acceptance

## L1-01 Nameplate and submittal check

**Purpose:** Confirm that the unit built is the unit ordered.  
**Where:** Site or factory only, not executable in the simulator

**Preconditions**

- Physical unit available

**Steps**

1. Compare nameplate data with the approved submittal
2. Check fan, valve, coil and drive part numbers
3. Record serial numbers and firmware versions

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | All data match the approved submittal, or deviations are listed and accepted | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L1-02 Coil capacity and airflow

**Purpose:** Prove sensible capacity at design conditions.  
**Where:** Site or factory only, not executable in the simulator

**Preconditions**

- Physical unit available

**Steps**

1. Set design air and water conditions on the factory rig
2. Run at 100 % fan speed until stable
3. Measure airflow, air temperatures, water flow and water temperatures

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Net sensible capacity and airflow meet the submittal within the agreed tolerance | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L1-03 Electrical safety

**Purpose:** Prove that the unit is safe to energise.  
**Where:** Site or factory only, not executable in the simulator

**Preconditions**

- Physical unit available

**Steps**

1. Measure protective earth continuity
2. Measure insulation resistance
3. Verify protective device settings

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Readings meet the applicable product standard and the submittal | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L1-04 Controller safe state at power-up

**Purpose:** Prove that no output is energised without a command.  
**Where:** Simulator

**Preconditions**

- Controller freshly started, no BMS enable

**Steps**

1. Start the controller with all enables off
2. Observe outputs for 60 s

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | No fan command at any time | | | |
| A2 | Valve commands stay at 0 % | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________

## L1-05 Controller timers

**Purpose:** Prove the protection timers against the sequence of operation.  
**Where:** Simulator

**Preconditions**

- Unit 1 running, units 2 and 3 disabled

**Steps**

1. Open the unit 1 feeder and time the power loss detection
2. Close the feeder and time the restart permission
3. Wait for the unit to run, inject a leak and time the trip

| # | Acceptance criterion | Measured | Pass / Fail | Evidence |
|---|---|---|---|---|
| A1 | Power loss declared after 1.0 s, +0.3 s / -0 s | | | |
| A2 | Restart permitted 5.0 s after supply return, ±0.3 s | | | |
| A3 | Leak trip after 2.0 s, +0.3 s / -0 s | | | |

Tested by: ____________  Witnessed by: ____________  Date: ____________
