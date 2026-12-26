"""Commissioning scripts for the CRAH group, levels 1 to 5."""
from bench import UNITS, fmt, physical, test

NORMAL = "Normal operation settled for 20 min: 300 kW, units 1 and 2 on duty, unit 3 on standby"
IDLE = "All units disabled, no trips, supply healthy"
OFF, STANDBY, STARTING, RUNNING, POWER_LOSS, RESTART, TRIPPED = 0, 1, 2, 3, 4, 5, 9


def idle(b):
    b.run(10)
    b.mark()


def within(x, lo, hi):
    return x is not None and lo <= x <= hi


# ---------------------------------------------------------------- Level 1
physical("L1-01", "Nameplate and submittal check", "Confirm that the unit built is the unit ordered.",
         ["Compare nameplate data with the approved submittal", "Check fan, valve, coil and drive part numbers",
          "Record serial numbers and firmware versions"],
         ["All data match the approved submittal, or deviations are listed and accepted"])
physical("L1-02", "Coil capacity and airflow", "Prove sensible capacity at design conditions.",
         ["Set design air and water conditions on the factory rig", "Run at 100 % fan speed until stable",
          "Measure airflow, air temperatures, water flow and water temperatures"],
         ["Net sensible capacity and airflow meet the submittal within the agreed tolerance"])
physical("L1-03", "Electrical safety", "Prove that the unit is safe to energise.",
         ["Measure protective earth continuity", "Measure insulation resistance", "Verify protective device settings"],
         ["Readings meet the applicable product standard and the submittal"])


@test("L1-04", "Controller safe state at power-up", "Prove that no output is energised without a command.",
      ["Controller freshly started, no BMS enable"],
      ["Start the controller with all enables off", "Observe outputs for 60 s"],
      {"A1": "No fan command at any time", "A2": "Valve commands stay at 0 %"})
def l1_04(b):
    seen = {"fan": False, "valve": 0.0}

    def watch():
        seen["fan"] |= any(b.io.axFanCmd)
        seen["valve"] = max(seen["valve"], *b.io.arValve)
    b.run(60, watch)
    b.check("A1", "command seen" if seen["fan"] else "none seen", not seen["fan"])
    b.check("A2", f"max {seen['valve']:.1f} %", seen["valve"] == 0)


@test("L1-05", "Controller timers", "Prove the protection timers against the sequence of operation.",
      ["Unit 1 running, units 2 and 3 disabled"],
      ["Open the unit 1 feeder and time the power loss detection", "Close the feeder and time the restart permission",
       "Wait for the unit to run, inject a leak and time the trip"],
      {"A1": "Power loss declared after 1.0 s, +0.3 s / -0 s", "A2": "Restart permitted 5.0 s after supply return, ±0.3 s",
       "A3": "Leak trip after 2.0 s, +0.3 s / -0 s"})
def l1_05(b):
    b.io.axEnable[1] = True
    b.run(120)
    b.mark()
    b.sim.axFeederOpen[1] = True
    t = b.until(lambda: b.unit(1).iState == POWER_LOSS, 10)
    b.check("A1", fmt(t), within(t, 1.0, 1.3))
    b.run(20)
    b.sim.axFeederOpen[1] = False
    t = b.until(lambda: b.unit(1).iState != POWER_LOSS, 20)
    b.check("A2", fmt(t), within(t, 4.7, 5.3))
    b.until(lambda: b.unit(1).iState == RUNNING, 60)
    b.sim.axLeakInject[1] = True
    t = b.until(lambda: b.unit(1).xAlmLeak, 10)
    b.check("A3", fmt(t), within(t, 2.0, 2.3))


# ---------------------------------------------------------------- Level 2
physical("L2-01", "Delivery inspection", "Find transport damage before installation.",
         ["Inspect packaging, casing, coil fins and fans", "Compare the delivery with the L1 record",
          "Photograph and log any damage"],
         ["No damage, or damage logged with an agreed repair"])
physical("L2-02", "Mechanical installation", "Confirm that the unit is installed as designed.",
         ["Check level, fixing, clearances and floor seal", "Check flow and return orientation and valve direction",
          "Review flushing, pressure test and water quality records", "Pour water into the drip tray"],
         ["Installation matches the drawings", "Pressure test and flushing records are signed", "Drip tray drains freely"])
physical("L2-03", "Electrical installation", "Confirm that the unit can be energised safely on site.",
         ["Check cable size, glanding, labels and torque marks", "Measure insulation resistance and phase rotation",
          "Confirm the feeder supplying each unit against the single-line diagram"],
         ["Records complete and within specification", "Each unit is fed from the source shown on the diagram"])


# ---------------------------------------------------------------- Level 3
@test("L3-01", "Input point-to-point", "Prove that each field signal reaches the right point in the controller.",
      [IDLE], ["For each unit, inject in turn: feeder open, drive fault, leak, sensor failure, dirty filter",
               "After each injection, read the same point on all three units", "Remove the signal and confirm it clears",
               "Inject and remove the fire stop"],
      {"A1": "15 of 15 unit signals change on the intended unit only", "A2": "15 of 15 signals return to normal",
       "A3": "Fire stop is received by all three units"})
def l3_01(b):
    idle(b)
    points = [("axFeederOpen", lambda u: not u.xPowerOk), ("axDriveFault", lambda u: u.xFanFault),
              ("axLeakInject", lambda u: u.xLeak), ("axSensorFail", lambda u: u.rSupplyTemp < 0),
              ("axFilterDirty", lambda u: u.rFilterDP > 250)]
    good = clear = 0
    for name, read in points:
        for i in UNITS:
            getattr(b.sim, name)[i] = True
            b.run(1)
            good += [read(b.unit(k)) for k in UNITS] == [k == i for k in UNITS]
            getattr(b.sim, name)[i] = False
            b.run(5)
            clear += not any(read(b.unit(k)) for k in UNITS)
    b.check("A1", f"{good} of 15", good == 15)
    b.check("A2", f"{clear} of 15", clear == 15)
    b.sim.xFireInject = True
    b.run(1)
    n = sum(b.unit(i).xFireStop for i in UNITS)
    b.check("A3", f"{n} of 3", n == 3)


@test("L3-02", "Output stroke test in manual", "Prove fan and valve travel over the full range.",
      [IDLE], ["For each unit alone, select manual", "Command the fan to 40, 70 and 100 %",
               "Command the valve to 0, 50 and 100 %", "Compare the actual position after each step"],
      {"A1": "Fan actual speed within ±2 % of command at every step", "A2": "Valve actual position within ±2 % at every step"})
def l3_02(b):
    idle(b)
    fan = valve = 0.0
    for i in UNITS:
        b.io.axManual[i], b.io.axEnable[i] = True, True
        b.io.arManFan[i], b.io.arManValve[i] = 40.0, 0.0
        b.run(90)
        for f, v in ((40.0, 0.0), (70.0, 50.0), (100.0, 100.0)):
            b.io.arManFan[i], b.io.arManValve[i] = f, v
            b.run(60)
            fan = max(fan, abs(b.sim.arFanActual[i] - f))
            valve = max(valve, abs(b.sim.arValveActual[i] - v))
        b.io.axManual[i], b.io.axEnable[i] = False, False
        b.run(60)
    b.check("A1", f"worst error {fan:.2f} %", fan <= 2)
    b.check("A2", f"worst error {valve:.2f} %", valve <= 2)


@test("L3-03", "Fan failure trip", "Prove the airflow supervision on each unit.",
      [IDLE], ["For each unit alone, seize the fan and enable the unit", "Time the trip from the fan command",
               "Free the fan and confirm that the unit stays tripped", "Reset and confirm that it starts"],
      {"A1": "Trip 10 s after the fan command, ±0.5 s, on 3 of 3 units", "A2": "Trip stays latched until reset on 3 of 3 units",
       "A3": "Unit runs after reset on 3 of 3 units"})
def l3_03(b):
    idle(b)
    times, latched, restarted = [], 0, 0
    for i in UNITS:
        b.sim.axFanSeized[i] = True
        b.io.axEnable[i] = True
        b.until(lambda: b.io.axFanCmd[i], 5)
        times.append(b.until(lambda: b.unit(i).xAlmFan, 20))
        b.sim.axFanSeized[i] = False
        b.run(30)
        latched += b.unit(i).iState == TRIPPED
        b.pulse(b.io, "xReset")
        restarted += b.until(lambda: b.unit(i).iState == RUNNING, 30) is not None
        b.io.axEnable[i] = False
        b.run(60)
    b.check("A1", ", ".join(map(fmt, times)), all(within(t, 9.5, 10.5) for t in times))
    b.check("A2", f"{latched} of 3", latched == 3)
    b.check("A3", f"{restarted} of 3", restarted == 3)


@test("L3-04", "Drive fault and leak trips", "Prove that each fault stops the unit and closes the valve.",
      [NORMAL], ["Inject a drive fault on unit 1", "Remove it, reset, and wait for the unit to be available",
                 "Inject a leak on unit 2"],
      {"A1": "Drive fault trips unit 1 within 2 s", "A2": "Leak trips unit 2 within 3 s",
       "A3": "Unit 2 fan command off and valve command 0 % after the trip"})
def l3_04(b):
    b.settle()
    b.sim.axDriveFault[1] = True
    t = b.until(lambda: b.unit(1).iState == TRIPPED, 10)
    b.check("A1", fmt(t), within(t, 0, 2))
    b.sim.axDriveFault[1] = False
    b.pulse(b.io, "xReset")
    b.run(60)
    b.sim.axLeakInject[2] = True
    t = b.until(lambda: b.unit(2).iState == TRIPPED, 10)
    b.check("A2", fmt(t), within(t, 0, 3))
    b.run(1)
    b.check("A3", f"fan {b.io.axFanCmd[2]}, valve {b.io.arValve[2]:.0f} %", not b.io.axFanCmd[2] and b.io.arValve[2] == 0)


@test("L3-05", "Supply sensor failure", "Prove that the unit fails to full cooling.",
      [NORMAL], ["Fail the unit 1 supply sensor", "Observe for 2 min", "Restore the sensor and observe for 10 min"],
      {"A1": "Sensor alarm within 3 s", "A2": "Valve command goes to 100 % and the unit keeps running",
       "A3": "Supply temperature within 22 ± 1 °C 10 min after the repair"})
def l3_05(b):
    b.settle()
    b.sim.axSensorFail[1] = True
    t = b.until(lambda: b.unit(1).xAlmSensor, 10)
    b.check("A1", fmt(t), within(t, 0, 3))
    b.run(120)
    b.check("A2", f"valve {b.io.arValve[1]:.0f} %, state {b.unit(1).iState}",
            b.io.arValve[1] == 100 and b.unit(1).iState == RUNNING)
    b.sim.axSensorFail[1] = False
    b.run(600)
    x = b.io.arSupplyTemp[1]
    b.check("A3", f"{x:.1f} °C", abs(x - 22) <= 1)


@test("L3-06", "Dirty filter and fire stop", "Prove the warning-only alarm and the site-wide stop.",
      [NORMAL], ["Set unit 1 filter pressure drop to 300 Pa for 30 s", "Inject the fire stop for 5 s, then remove it",
                 "Wait 60 s, then reset"],
      {"A1": "Filter alarm raised and unit 1 keeps running", "A2": "All fan commands off within 1 s of the fire stop",
       "A3": "No restart before the reset", "A4": "Two units running within 60 s of the reset"})
def l3_06(b):
    b.settle()
    b.sim.axFilterDirty[1] = True
    b.run(30)
    b.check("A1", f"alarm {b.unit(1).xAlmFilter}, state {b.unit(1).iState}",
            b.unit(1).xAlmFilter and b.unit(1).iState == RUNNING)
    b.sim.xFireInject = True
    t = b.until(lambda: not any(b.io.axFanCmd), 10)
    b.check("A2", fmt(t), within(t, 0, 1))
    b.run(5)
    b.sim.xFireInject = False
    b.run(60)
    b.check("A3", f"states {b.states()}", b.states() == [TRIPPED] * 3)
    b.pulse(b.io, "xReset")
    t = b.until(lambda: b.states().count(RUNNING) >= 2, 60)
    b.check("A4", fmt(t), t is not None)


# ---------------------------------------------------------------- Level 4
@test("L4-01", "Steady control at design load", "Prove stable temperature and pressure control.",
      [NORMAL], ["Observe for 30 min without changes"],
      {"A1": "Supply temperature of duty units within 22 ± 1 °C", "A2": "Floor pressure within 12 ± 2 Pa",
       "A3": "Cold aisle within 18 to 27 °C", "A4": "Unit 3 stays on standby"})
def l4_01(b):
    b.settle()
    s, p, c, st = [], [], [], set()

    def watch():
        s.extend(b.io.arSupplyTemp[i] for i in (1, 2))
        p.append(b.io.rFloorPressure)
        c.append(b.sim.rColdAisle)
        st.add(b.unit(3).iState)
    b.run(1800, watch)
    b.check("A1", f"{min(s):.1f} to {max(s):.1f} °C", min(s) >= 21 and max(s) <= 23)
    b.check("A2", f"{min(p):.1f} to {max(p):.1f} Pa", min(p) >= 10 and max(p) <= 14)
    b.check("A3", f"{min(c):.1f} to {max(c):.1f} °C", min(c) >= 18 and max(c) <= 27)
    b.check("A4", f"states seen {sorted(st)}", st == {STANDBY})


@test("L4-02", "Load step", "Prove the response to a sudden change in IT load.",
      ["150 kW settled for 20 min, units 1 and 2 on duty"], ["Raise the IT load to 300 kW in one step", "Observe for 20 min"],
      {"A1": "Cold aisle never above 27 °C", "A2": "Supply temperature back within 22 ± 1 °C within 10 min and stays there"},
      trend=True)
def l4_02(b):
    b.sim.rITLoad = 150.0
    b.settle()
    b.sim.rITLoad = 300.0
    last, peak = [0.0], [0.0]

    def watch():
        peak[0] = max(peak[0], b.sim.rColdAisle)
        if any(abs(b.io.arSupplyTemp[i] - 22) > 1 for i in (1, 2)):
            last[0] = b.t
    b.run(1200, watch)
    b.check("A1", f"peak {peak[0]:.1f} °C", peak[0] <= 27)
    b.check("A2", f"last outside at {last[0]:.0f} s", last[0] <= 600)


@test("L4-03", "Duty unit failure", "Prove N+1: the standby unit takes over without operator action.",
      [NORMAL], ["Seize the unit 1 fan", "Observe for 15 min"],
      {"A1": "Unit 3 running within 30 s of the failure", "A2": "Cold aisle never above 27 °C",
       "A3": "Redundancy alarm raised", "A4": "Floor pressure within 12 ± 2 Pa at the end"}, trend=True)
def l4_03(b):
    b.settle()
    b.sim.axFanSeized[1] = True
    peak = [0.0]

    def watch():
        peak[0] = max(peak[0], b.sim.rColdAisle)
        if b.unit(3).iState == RUNNING and len(peak) == 1:
            peak.append(b.t)
    b.run(900, watch)
    t = peak[1] if len(peak) > 1 else None
    b.check("A1", fmt(t), within(t, 0, 30))
    b.check("A2", f"peak {peak[0]:.1f} °C", peak[0] <= 27)
    b.check("A3", b.group.xAlmRedundancy, b.group.xAlmRedundancy)
    b.check("A4", f"{b.io.rFloorPressure:.1f} Pa", abs(b.io.rFloorPressure - 12) <= 2)


@test("L4-04", "Lead rotation", "Prove that the planned changeover does not disturb the room.",
      [NORMAL], ["Send one rotation command", "Observe for 15 min"],
      {"A1": "Units 2 and 3 on duty, unit 1 on standby", "A2": "Cold aisle never above 27 °C", "A3": "No trips"})
def l4_04(b):
    b.settle()
    b.pulse(b.io, "xRotate")
    peak = [0.0]
    b.run(900, lambda: peak.__setitem__(0, max(peak[0], b.sim.rColdAisle)))
    b.check("A1", f"states {b.states()}", b.states() == [STANDBY, RUNNING, RUNNING])
    b.check("A2", f"peak {peak[0]:.1f} °C", peak[0] <= 27)
    b.check("A3", f"states {b.states()}", TRIPPED not in b.states())


@test("L4-05", "Valve stuck closed", "Prove that a hidden loss of cooling is detected and compensated.",
      [NORMAL], ["Disable unit 1 until its valve closes", "Block the valve and enable the unit again", "Observe for 20 min"],
      {"A1": "High supply temperature alarm on unit 1 within 5 min of its restart", "A2": "Third unit started by the group",
       "A3": "Cold aisle at or below 27 °C at the end"}, trend=True)
def l4_05(b):
    b.settle()
    b.io.axEnable[1] = False
    b.run(120)
    b.sim.axValveStuck[1] = True
    b.io.axEnable[1] = True
    b.mark()
    seen = {}

    def watch():
        if b.unit(1).xAlmSupplyHigh:
            seen.setdefault("alarm", b.t)
        if b.states() == [RUNNING] * 3:
            seen.setdefault("third", b.t)
    b.run(1200, watch)
    b.check("A1", fmt(seen.get("alarm")), within(seen.get("alarm"), 0, 300))
    b.check("A2", fmt(seen.get("third")), "third" in seen)
    b.check("A3", f"{b.sim.rColdAisle:.1f} °C", b.sim.rColdAisle <= 27)


@test("L4-06", "Supply dip of 0.5 s", "Prove that short dips are ridden through.",
      [NORMAL], ["Open all three unit feeders for 0.5 s", "Observe for 5 min"],
      {"A1": "No unit declares power loss", "A2": "No trips", "A3": "Both duty fans back above 40 % within 15 s",
       "A4": "Cold aisle never above 27 °C"}, trend=True)
def l4_06(b):
    b.settle()
    for i in UNITS:
        b.sim.axFeederOpen[i] = True
    b.run(0.5)
    for i in UNITS:
        b.sim.axFeederOpen[i] = False
    seen, peak, low = set(), [0.0], [0.0]

    def watch():
        seen.update(b.states())
        peak[0] = max(peak[0], b.sim.rColdAisle)
        if min(b.sim.arFanActual[i] for i in (1, 2)) < 40:
            low[0] = b.t
    b.run(300, watch)
    b.check("A1", f"states seen {sorted(seen)}", POWER_LOSS not in seen)
    b.check("A2", f"states seen {sorted(seen)}", TRIPPED not in seen)
    b.check("A3", f"last below 40 % at {low[0]:.1f} s", low[0] <= 15)
    b.check("A4", f"peak {peak[0]:.1f} °C", peak[0] <= 27)


@test("L4-07", "Loss of one unit feeder", "Prove cover and automatic return after a local power loss.",
      [NORMAL], ["Open the unit 1 feeder for 60 s", "Close it and observe for 15 min"],
      {"A1": "Unit 3 running within 30 s of the loss", "A2": "Unit 1 running within 30 s of supply return, without reset",
       "A3": "No trips", "A4": "Cold aisle never above 27 °C", "A5": "Back to two duty units after the recovery period"}, trend=True)
def l4_07(b):
    b.settle()
    seen, peak = set(), [0.0]

    def watch():
        seen.update(b.states())
        peak[0] = max(peak[0], b.sim.rColdAisle)
    b.sim.axFeederOpen[1] = True
    first = [None]

    def watch3():
        watch()
        if first[0] is None and b.unit(3).iState == RUNNING:
            first[0] = b.t
    b.run(60, watch3)
    b.check("A1", fmt(first[0]), within(first[0], 0, 30))
    b.sim.axFeederOpen[1] = False
    back = b.until(lambda: b.unit(1).iState == RUNNING, 60)
    b.check("A2", fmt(back), within(back, 0, 30))
    b.run(900, watch)
    b.check("A3", f"states seen {sorted(seen)}", TRIPPED not in seen)
    b.check("A4", f"peak {peak[0]:.1f} °C", peak[0] <= 27)
    b.check("A5", f"states {b.states()}", b.states() == [RUNNING, RUNNING, STANDBY])


@test("L4-08", "Trip memory through a power loss", "Prove that a power cycle cannot clear a safety trip.",
      [NORMAL], ["Inject a leak on unit 1, then remove it without a reset", "Open all feeders for 30 s and restart the controller",
                 "Close the feeders and observe for 2 min", "Reset"],
      {"A1": "Unit 1 still tripped on leak after the restart", "A2": "Units 2 and 3 running",
       "A3": "Unit 1 available again after the reset"})
def l4_08(b):
    b.settle()
    b.sim.axLeakInject[1] = True
    b.run(5)
    b.sim.axLeakInject[1] = False
    for i in UNITS:
        b.sim.axFeederOpen[i] = True
    b.run(15)
    b.m.restart_controller()
    b.run(15)
    for i in UNITS:
        b.sim.axFeederOpen[i] = False
    b.run(120)
    b.check("A1", f"state {b.unit(1).iState}, leak trip {b.unit(1).xAlmLeak}", b.unit(1).iState == TRIPPED and b.unit(1).xAlmLeak)
    b.check("A2", f"states {b.states()}", b.states()[1:] == [RUNNING, RUNNING])
    b.pulse(b.io, "xReset")
    b.run(5)
    b.check("A3", b.unit(1).xAvailable, b.unit(1).xAvailable)


@test("L4-09", "Chilled water failure", "Prove that losing cooling on every unit does not stop the group.",
      [NORMAL], ["Fail the chiller with the chilled water already at 22 °C", "Observe for 20 min"],
      {"A1": "High supply temperature alarm on both duty units", "A2": "Never fewer than two units running after the alarms",
       "A3": "All three units running at the end"})
def l4_09(b):
    b.settle()
    b.sim.xChillerFail = True
    b.sim.rChwSupply = 22.0
    low, alarms = [3], set()

    def watch():
        alarms.update(i for i in UNITS if b.unit(i).xAlmSupplyHigh)
        if alarms >= {1, 2}:
            low[0] = min(low[0], b.states().count(RUNNING))
    b.run(1200, watch)
    b.check("A1", f"alarms on units {sorted(alarms)}", alarms >= {1, 2})
    b.check("A2", f"minimum {low[0]}", low[0] >= 2)
    b.check("A3", f"states {b.states()}", b.states() == [RUNNING] * 3)


# ---------------------------------------------------------------- Level 5
def outage(b, seconds, watch=None):
    """Runs a power event and returns peak, recovery time, start times and states seen."""
    d = dict(peak=0.0, last_hot=0.0, starts={}, seen=set(), back=None)
    was = {i: b.unit(i).xFanCmd for i in UNITS}

    def w():
        c = b.sim.rColdAisle
        d["peak"] = max(d["peak"], c)
        if c > 27:
            d["last_hot"] = b.t
        d["seen"].update(b.states())
        if d["back"] is None and b.sim.xBusOk and b.t > 1:
            d["back"] = b.t
        for i in UNITS:
            if b.unit(i).xFanCmd and not was[i]:
                d["starts"][i] = b.t
            was[i] = b.unit(i).xFanCmd
        if watch:
            watch()
    b.run(seconds, w)
    return d


def stagger(d):
    s = sorted(d["starts"].values())
    return [round(b - a, 1) for a, b in zip(s, s[1:])]


@test("L5-01", "Utility loss with generator start", "Prove the full chain: utility, generator, transfer, CRAHs, chilled water.",
      [NORMAL, "Generator in auto, ready 10 s after the start signal"],
      ["Open the utility supply", "Do not touch the controls for 15 min", "Record source, fan starts, chiller and cold aisle"],
      {"A1": "Bus back on generator within 15 s", "A2": "All three units running within 30 s of bus return",
       "A3": "Fan starts at least 4 s apart", "A4": "Cold aisle peak at or below 32 °C",
       "A5": "Cold aisle at or below 27 °C no later than 5 min after the loss", "A6": "No trips and no reset needed",
       "A7": "Chilled water supply never above 18 °C while the chiller restarts"}, trend=True)
def l5_01(b):
    b.settle()
    b.sim.xUtilityOk = False
    run3, chw = [None], [0.0]

    def w():
        chw[0] = max(chw[0], b.sim.rChwSupply)
        if run3[0] is None and b.sim.xBusOk and b.states() == [RUNNING] * 3:
            run3[0] = b.t
    d = outage(b, 900, w)
    b.check("A1", fmt(d["back"]), within(d["back"], 0, 15))
    t = None if run3[0] is None else run3[0] - d["back"]
    b.check("A2", fmt(t), within(t, 0, 30))
    b.check("A3", f"gaps {stagger(d)} s", len(d["starts"]) == 3 and min(stagger(d)) >= 4)
    b.check("A4", f"peak {d['peak']:.1f} °C", d["peak"] <= 32)
    b.check("A5", f"last above 27 °C at {d['last_hot']:.0f} s" if d["last_hot"] else "never above 27 °C", d["last_hot"] <= 300)
    b.check("A6", f"states seen {sorted(d['seen'])}", TRIPPED not in d["seen"])
    b.check("A7", f"peak {chw[0]:.1f} °C", chw[0] <= 18)


@test("L5-02", "Return to utility", "Prove that the retransfer break is ridden through.",
      ["Site on generator for 15 min after L5-01"], ["Restore the utility", "Wait for the open-transition retransfer (0.5 s break)",
                                                       "Observe for 20 min"],
      {"A1": "Bus back on utility", "A2": "No unit declares power loss on the retransfer", "A3": "No trips",
       "A4": "Cold aisle never above 27 °C", "A5": "Chiller running again at the end",
       "A6": "Group back to two duty units at the end"}, trend=True)
def l5_02(b):
    b.settle()
    b.sim.xUtilityOk = False
    b.run(900)
    b.mark()
    b.sim.xUtilityOk = True
    d = outage(b, 1200)
    b.check("A1", f"source {b.sim.iSource}", b.sim.iSource == 1)
    b.check("A2", f"states seen {sorted(d['seen'])}", POWER_LOSS not in d["seen"])
    b.check("A3", f"states seen {sorted(d['seen'])}", TRIPPED not in d["seen"])
    b.check("A4", f"peak {d['peak']:.1f} °C", d["peak"] <= 27)
    b.check("A5", b.sim.xChillerOn, b.sim.xChillerOn)
    b.check("A6", f"states {b.states()}", b.states().count(RUNNING) == 2)


@test("L5-03", "Utility loss with a failed CRAH", "Prove that N+1 holds when a unit fails to restart on generator.",
      [NORMAL], ["Seize the unit 1 fan at the moment the utility is lost", "Observe for 15 min"],
      {"A1": "Unit 1 trips on fan failure", "A2": "Units 2 and 3 running within 30 s of bus return",
       "A3": "Cold aisle peak at or below 32 °C", "A4": "Cold aisle at or below 27 °C no later than 5 min after the loss"}, trend=True)
def l5_03(b):
    b.settle()
    b.sim.xUtilityOk = False
    b.sim.axFanSeized[1] = True
    t2 = [None]

    def w():
        if t2[0] is None and b.sim.xBusOk and b.states()[1:] == [RUNNING] * 2:
            t2[0] = b.t
    d = outage(b, 900, w)
    b.check("A1", f"state {b.unit(1).iState}", b.unit(1).iState == TRIPPED and b.unit(1).xAlmFan)
    t = None if t2[0] is None else t2[0] - d["back"]
    b.check("A2", fmt(t), within(t, 0, 30))
    b.check("A3", f"peak {d['peak']:.1f} °C", d["peak"] <= 32)
    b.check("A4", f"last above 27 °C at {d['last_hot']:.0f} s" if d["last_hot"] else "never above 27 °C", d["last_hot"] <= 300)


@test("L5-04", "Utility loss with a slow generator", "Find out whether the room survives a second start attempt.",
      [NORMAL, "Generator ready only 45 s after the start signal"], ["Open the utility supply", "Observe for 15 min"],
      {"A1": "All units restart without a reset", "A2": "Cold aisle peak at or below 32 °C",
       "A3": "Cold aisle at or below 27 °C no later than 5 min after the loss"}, trend=True)
def l5_04(b):
    b.settle()
    b.sim.rGenStartS = 45.0
    b.sim.xUtilityOk = False
    d = outage(b, 900)
    b.check("A1", f"states {b.states()}", TRIPPED not in d["seen"] and len(d["starts"]) == 3)
    b.check("A2", f"peak {d['peak']:.1f} °C", d["peak"] <= 32)
    b.check("A3", f"last above 27 °C at {d['last_hot']:.0f} s", d["last_hot"] <= 300)


@test("L5-05", "Utility loss without generator", "Measure the time available before the room overheats.",
      [NORMAL, "Generator inhibited"], ["Open the utility supply", "Record the time to 27 °C and to 32 °C",
                                         "Restore the utility after 120 s and observe for 20 min"],
      {"A1": "Time to 32 °C is recorded for the emergency procedure", "A2": "All units restart without a reset",
       "A3": "Cold aisle at or below 27 °C no later than 5 min after supply return"}, trend=True)
def l5_05(b):
    b.settle()
    b.sim.xGenFail = True
    b.sim.xUtilityOk = False
    cross = {}

    def w():
        for lim in (27, 32):
            if b.sim.rColdAisle > lim:
                cross.setdefault(lim, b.t)
        if b.t >= 120:
            b.sim.xUtilityOk = True
    d = outage(b, 1320, w)
    b.check("A1", f"27 °C at {fmt(cross.get(27))}, 32 °C at {fmt(cross.get(32))}", 32 in cross)
    b.check("A2", f"states seen {sorted(d['seen'])}", TRIPPED not in d["seen"] and len(d["starts"]) == 3)
    b.check("A3", f"last above 27 °C {d['last_hot'] - 120:.0f} s after return, peak {d['peak']:.1f} °C", d["last_hot"] - 120 <= 300)
