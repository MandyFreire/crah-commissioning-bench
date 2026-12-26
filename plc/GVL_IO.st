VAR_GLOBAL
    (* Commands from the BMS *)
    axEnable        : ARRAY[1..3] OF BOOL;
    axManual        : ARRAY[1..3] OF BOOL;
    arManFan        : ARRAY[1..3] OF REAL;
    arManValve      : ARRAY[1..3] OF REAL;
    xReset          : BOOL;
    xRotate         : BOOL;
    rSupplySP       : REAL := 22.0;
    rPressureSP     : REAL := 12.0;
    (* Field inputs *)
    axPowerOk       : ARRAY[1..3] OF BOOL;
    axFanRunFb      : ARRAY[1..3] OF BOOL;
    axFanFault      : ARRAY[1..3] OF BOOL;
    axLeak          : ARRAY[1..3] OF BOOL;
    arSupplyTemp    : ARRAY[1..3] OF REAL;
    arFilterDP      : ARRAY[1..3] OF REAL;
    xFireStop       : BOOL;
    rFloorPressure  : REAL;
    rColdAisle      : REAL;
    (* Field outputs *)
    axFanCmd        : ARRAY[1..3] OF BOOL;
    arFanSpeed      : ARRAY[1..3] OF REAL;
    arValve         : ARRAY[1..3] OF REAL;
END_VAR
