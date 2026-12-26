VAR_GLOBAL
    (* Fault injection and load. Simulation only, not part of the control scope *)
    rITLoad         : REAL := 300.0;   (* kW *)
    xUtilityOk      : BOOL := TRUE;
    xGenFail        : BOOL := FALSE;
    rGenStartS      : REAL := 10.0;    (* s from start command to ready *)
    rRetransferS    : REAL := 60.0;    (* s of healthy utility before retransfer *)
    axFeederOpen    : ARRAY[1..3] OF BOOL;
    axFanSeized     : ARRAY[1..3] OF BOOL;
    axDriveFault    : ARRAY[1..3] OF BOOL;
    axLeakInject    : ARRAY[1..3] OF BOOL;
    axSensorFail    : ARRAY[1..3] OF BOOL;
    axFilterDirty   : ARRAY[1..3] OF BOOL;
    axValveStuck    : ARRAY[1..3] OF BOOL;
    xFireInject     : BOOL;
    xChillerFail    : BOOL;
    (* Plant state, for trending *)
    xBusOk          : BOOL := TRUE;
    iSource         : INT := 1;        (* 0 none, 1 utility, 2 generator *)
    rHotAisle       : REAL := 34.0;
    rColdAisle      : REAL := 22.0;
    rChwSupply      : REAL := 14.3;
    xChillerOn      : BOOL := TRUE;
    arFanActual     : ARRAY[1..3] OF REAL;
    arValveActual   : ARRAY[1..3] OF REAL;
    rCooling        : REAL;            (* kW removed by the coils *)
END_VAR
