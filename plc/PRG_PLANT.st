PROGRAM PRG_PLANT
VAR CONSTANT
    STEP_S          : REAL := 0.1;     (* s *)
    CP              : REAL := 1.006;   (* kJ/kgK, air *)
    UNIT_FLOW       : REAL := 15.0;    (* kg/s per unit at 100 % *)
    IT_FLOW         : REAL := 25.0;    (* kg/s through the racks *)
    AISLE_CAP       : REAL := 900.0;   (* kJ/K, each aisle *)
    TANK_CAP        : REAL := 41900.0; (* kJ/K, 10 m3 buffer tank *)
    CHILLER_KW      : REAL := 450.0;
END_VAR
VAR
    i               : INT;
    tonGen          : TON;
    tonRetransfer   : TON;
    tonBreak        : TON;
    tonChiller      : TON;
    atonDrive       : ARRAY[1..3] OF TON;
    xTransfer       : BOOL;
    xPowered        : BOOL;
    rFlow           : REAL;
    rTotalFlow      : REAL;
    rSupplyMix      : REAL;
    rAirOff         : REAL;
    rHeat           : REAL;
    rRecirc         : REAL;
    rBypass         : REAL;
    rChiller        : REAL;
    arSensor        : ARRAY[1..3] OF REAL := [22.0, 22.0, 22.0];
END_VAR
(* 1. Electrical: utility, generator and open-transition transfer switch *)
tonGen(IN := NOT GVL_SIM.xUtilityOk AND NOT GVL_SIM.xGenFail, PT := REAL_TO_TIME(GVL_SIM.rGenStartS * 1000.0));
tonRetransfer(IN := GVL_SIM.xUtilityOk AND (GVL_SIM.iSource = 2), PT := REAL_TO_TIME(GVL_SIM.rRetransferS * 1000.0));
IF (GVL_SIM.iSource = 1) AND NOT GVL_SIM.xUtilityOk THEN
    GVL_SIM.iSource := 0;
ELSIF (GVL_SIM.iSource = 0) AND NOT xTransfer THEN
    IF GVL_SIM.xUtilityOk THEN
        GVL_SIM.iSource := 1;
    ELSIF tonGen.Q THEN
        GVL_SIM.iSource := 2;
    END_IF
ELSIF (GVL_SIM.iSource = 2) AND tonRetransfer.Q THEN
    GVL_SIM.iSource := 0;
    xTransfer := TRUE;
END_IF
tonBreak(IN := xTransfer, PT := T#500MS);
IF tonBreak.Q THEN
    xTransfer := FALSE;
END_IF
GVL_SIM.xBusOk := GVL_SIM.iSource > 0;

(* 2. Units: drive, fan, valve and coil *)
rTotalFlow := 0.0;
rSupplyMix := 0.0;
rHeat := 0.0;
FOR i := 1 TO 3 DO
    xPowered := GVL_SIM.xBusOk AND NOT GVL_SIM.axFeederOpen[i];
    atonDrive[i](IN := xPowered, PT := T#3S);   (* drive boot time *)
    IF atonDrive[i].Q AND GVL_IO.axFanCmd[i] AND NOT GVL_SIM.axFanSeized[i] AND NOT GVL_SIM.axDriveFault[i] THEN
        GVL_SIM.arFanActual[i] := GVL_SIM.arFanActual[i] + (GVL_IO.arFanSpeed[i] - GVL_SIM.arFanActual[i]) * STEP_S / 3.0;
    ELSE
        GVL_SIM.arFanActual[i] := GVL_SIM.arFanActual[i] - GVL_SIM.arFanActual[i] * STEP_S / 6.0;
    END_IF
    IF NOT GVL_SIM.axValveStuck[i] THEN
        GVL_SIM.arValveActual[i] := LIMIT(GVL_SIM.arValveActual[i] - 1.67 * STEP_S, GVL_IO.arValve[i], GVL_SIM.arValveActual[i] + 1.67 * STEP_S);
    END_IF
    rFlow := UNIT_FLOW * GVL_SIM.arFanActual[i] / 100.0;
    rAirOff := GVL_SIM.rHotAisle - 0.85 * GVL_SIM.arValveActual[i] / 100.0 * (GVL_SIM.rHotAisle - GVL_SIM.rChwSupply);
    rTotalFlow := rTotalFlow + rFlow;
    rSupplyMix := rSupplyMix + rFlow * rAirOff;
    rHeat := rHeat + rFlow * CP * (GVL_SIM.rHotAisle - rAirOff);
    IF GVL_SIM.arFanActual[i] > 10.0 THEN
        arSensor[i] := arSensor[i] + (rAirOff - arSensor[i]) * STEP_S / 15.0;
    ELSE
        arSensor[i] := arSensor[i] + (GVL_SIM.rColdAisle - arSensor[i]) * STEP_S / 60.0;
    END_IF

    GVL_IO.axPowerOk[i] := xPowered;
    GVL_IO.axFanRunFb[i] := GVL_SIM.arFanActual[i] > 20.0;
    GVL_IO.axFanFault[i] := NOT atonDrive[i].Q OR GVL_SIM.axDriveFault[i];
    GVL_IO.axLeak[i] := GVL_SIM.axLeakInject[i];
    GVL_IO.arSupplyTemp[i] := SEL(GVL_SIM.axSensorFail[i], arSensor[i], -50.0);
    GVL_IO.arFilterDP[i] := SEL(GVL_SIM.axFilterDirty[i], 120.0, 300.0);
END_FOR
GVL_SIM.rCooling := rHeat;

(* 3. Data hall: contained aisles. Missing CRAH air is made up by recirculation *)
IF rTotalFlow > 0.01 THEN
    rSupplyMix := rSupplyMix / rTotalFlow;
END_IF
rRecirc := MAX(0.0, IT_FLOW - rTotalFlow);
rBypass := MAX(0.0, rTotalFlow - IT_FLOW);
GVL_SIM.rColdAisle := GVL_SIM.rColdAisle + (rTotalFlow * (rSupplyMix - GVL_SIM.rColdAisle)
    + rRecirc * (GVL_SIM.rHotAisle - GVL_SIM.rColdAisle)) * CP * STEP_S / AISLE_CAP;
GVL_SIM.rHotAisle := GVL_SIM.rHotAisle + (GVL_SIM.rITLoad + (IT_FLOW + rBypass) * CP * (GVL_SIM.rColdAisle - GVL_SIM.rHotAisle)) * STEP_S / AISLE_CAP;
GVL_IO.rColdAisle := GVL_SIM.rColdAisle;
GVL_IO.rFloorPressure := 12.0 * (rTotalFlow / IT_FLOW) * (rTotalFlow / IT_FLOW);
GVL_IO.xFireStop := GVL_SIM.xFireInject;

(* 4. Chilled water: pumps on UPS, chiller restarts 180 s after power returns *)
tonChiller(IN := GVL_SIM.xBusOk, PT := T#180S);
GVL_SIM.xChillerOn := tonChiller.Q AND NOT GVL_SIM.xChillerFail;
rChiller := 0.0;
IF GVL_SIM.xChillerOn THEN
    rChiller := CHILLER_KW * LIMIT(0.0, (GVL_SIM.rChwSupply - 13.0) / 2.0, 1.0);
END_IF
GVL_SIM.rChwSupply := GVL_SIM.rChwSupply + (rHeat - rChiller) * STEP_S / TANK_CAP;
