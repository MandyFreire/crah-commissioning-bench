PROGRAM PRG_CRAH
VAR CONSTANT
    CYCLE           : REAL := 0.1;   (* s, must match the task interval *)
END_VAR
VAR
    fbUnit          : ARRAY[1..3] OF FB_CRAH;
    fbGroup         : FB_CRAH_Group;
    i               : INT;
END_VAR
FOR i := 1 TO 3 DO
    fbGroup.axAvailable[i] := fbUnit[i].xAvailable;
    fbGroup.axDegraded[i] := fbUnit[i].xDegraded;
    fbGroup.axPowerEvent[i] := fbUnit[i].xPowerEvent;
    fbGroup.axRunning[i] := fbUnit[i].iState = 3;
END_FOR
fbGroup(xRotate := GVL_IO.xRotate, rPressure := GVL_IO.rFloorPressure,
        rPressureSP := GVL_IO.rPressureSP, rColdAisle := GVL_IO.rColdAisle, rCycle := CYCLE);

FOR i := 1 TO 3 DO
    fbUnit[i](iUnitID := i, xEnable := GVL_IO.axEnable[i], xRunRequest := fbGroup.axRun[i],
        xManual := GVL_IO.axManual[i], rManFan := GVL_IO.arManFan[i], rManValve := GVL_IO.arManValve[i],
        xReset := GVL_IO.xReset, xPowerOk := GVL_IO.axPowerOk[i], xFanRunFb := GVL_IO.axFanRunFb[i],
        xFanFault := GVL_IO.axFanFault[i], xLeak := GVL_IO.axLeak[i], xFireStop := GVL_IO.xFireStop,
        rSupplyTemp := GVL_IO.arSupplyTemp[i], rSupplySP := GVL_IO.rSupplySP,
        rFilterDP := GVL_IO.arFilterDP[i], rFanRef := fbGroup.rFanRef, rCycle := CYCLE);
    GVL_IO.axFanCmd[i] := fbUnit[i].xFanCmd;
    GVL_IO.arFanSpeed[i] := fbUnit[i].rFanSpeed;
    GVL_IO.arValve[i] := fbUnit[i].rValve;
END_FOR
