FUNCTION_BLOCK FB_CRAH_Group
VAR_INPUT
    axAvailable     : ARRAY[1..3] OF BOOL;
    axDegraded      : ARRAY[1..3] OF BOOL;   (* units that run without cooling *)
    axPowerEvent    : ARRAY[1..3] OF BOOL;
    axRunning       : ARRAY[1..3] OF BOOL;
    iDuty           : INT := 2;
    xRotate         : BOOL;
    rPressure       : REAL;
    rPressureSP     : REAL;
    rColdAisle      : REAL;
    rCycle          : REAL;
END_VAR
VAR_OUTPUT
    axRun           : ARRAY[1..3] OF BOOL;
    rFanRef         : REAL;
    xRecovery       : BOOL;   (* all units run after a power event *)
    xAlmColdAisle   : BOOL;
    xAlmRedundancy  : BOOL;   (* fewer than duty + 1 units available *)
END_VAR
VAR RETAIN
    iLead           : INT := 1;
END_VAR
VAR
    tofRecovery     : TOF;
    tonHigh         : TON;
    tonNormal       : TON;
    rtRotate        : R_TRIG;
    fbFanPI         : FB_PI;
    i               : INT;
    iIdx            : INT;
    iCount          : INT;
    iAvail          : INT;
    iHealthy        : INT;
    xUse            : BOOL;
    iNeeded         : INT;
    xAnyRunning     : BOOL;
END_VAR
rtRotate(CLK := xRotate);
IF rtRotate.Q THEN
    iLead := iLead MOD 3 + 1;
END_IF

tofRecovery(IN := axPowerEvent[1] OR axPowerEvent[2] OR axPowerEvent[3], PT := T#600S);
xRecovery := tofRecovery.Q;

tonHigh(IN := rColdAisle > 27.0, PT := T#30S);
tonNormal(IN := rColdAisle < 25.0, PT := T#300S);
IF tonHigh.Q THEN
    xAlmColdAisle := TRUE;
ELSIF tonNormal.Q THEN
    xAlmColdAisle := FALSE;
END_IF

iNeeded := iDuty;
IF xRecovery OR xAlmColdAisle THEN
    iNeeded := 3;
END_IF

(* A degraded unit blows warm air into the cold aisle. It is dropped only while enough
   healthy units remain, so a chilled water failure never stops the whole group *)
iHealthy := 0;
FOR i := 1 TO 3 DO
    IF axAvailable[i] AND NOT axDegraded[i] THEN
        iHealthy := iHealthy + 1;
    END_IF
END_FOR

iCount := 0;
iAvail := 0;
xAnyRunning := FALSE;
FOR i := 0 TO 2 DO
    iIdx := (iLead - 1 + i) MOD 3 + 1;
    xUse := axAvailable[iIdx] AND (NOT axDegraded[iIdx] OR (iHealthy < iDuty));
    axRun[iIdx] := xUse AND (iCount < iNeeded);
    IF axRun[iIdx] THEN
        iCount := iCount + 1;
    END_IF
    IF axAvailable[iIdx] AND NOT axDegraded[iIdx] THEN
        iAvail := iAvail + 1;
    END_IF
    xAnyRunning := xAnyRunning OR axRunning[iIdx];
END_FOR
xAlmRedundancy := iAvail < iDuty + 1;

(* One pressure loop for all units, so the fans do not fight each other *)
fbFanPI(xEnable := xAnyRunning, rError := rPressureSP - rPressure, rKp := 2.0, rTi := 10.0,
        rOutMin := 40.0, rOutMax := 100.0, rPreload := 80.0, rCycle := rCycle);
rFanRef := fbFanPI.rOut;
