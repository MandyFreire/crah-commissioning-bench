FUNCTION_BLOCK FB_CRAH
VAR_INPUT
    iUnitID         : INT;
    xEnable         : BOOL;
    xRunRequest     : BOOL;   (* from the group controller *)
    xManual         : BOOL;
    rManFan         : REAL;
    rManValve       : REAL;
    xReset          : BOOL;
    xPowerOk        : BOOL;   (* phase monitor on the fan supply *)
    xFanRunFb       : BOOL;   (* airflow switch *)
    xFanFault       : BOOL;   (* drive fault relay, also TRUE with the drive unpowered *)
    xLeak           : BOOL;
    xFireStop       : BOOL;
    rSupplyTemp     : REAL;
    rSupplySP       : REAL;
    rFilterDP       : REAL;
    rFanRef         : REAL;   (* from the group controller *)
    rCycle          : REAL;
END_VAR
VAR_OUTPUT
    xFanCmd         : BOOL;
    rFanSpeed       : REAL;
    rValve          : REAL;
    iState          : INT;    (* see constants below *)
    xAvailable      : BOOL;
    xPowerEvent     : BOOL;   (* loss detected or restart in progress *)
    xAlmFan         : BOOL;
    xAlmLeak        : BOOL;
    xAlmFire        : BOOL;
    xAlmSensor      : BOOL;
    xAlmSupplyHigh  : BOOL;
    xAlmFilter      : BOOL;
    xAlmPower       : BOOL;
    xDegraded       : BOOL;   (* ran without cooling, latched until reset *)
END_VAR
VAR CONSTANT
    OFF             : INT := 0;
    STANDBY         : INT := 1;
    STARTING        : INT := 2;
    RUNNING         : INT := 3;
    POWER_LOSS      : INT := 4;
    RESTART_DELAY   : INT := 5;
    TRIPPED         : INT := 9;
    FAN_MIN         : REAL := 40.0;   (* % *)
    FAN_RAMP        : REAL := 5.0;    (* %/s *)
END_VAR
VAR RETAIN
    xTripFan        : BOOL;
    xTripLeak       : BOOL;
    xTripFire       : BOOL;
    xCoolingLost    : BOOL;
    rValveHold      : REAL := 50.0;
END_VAR
VAR
    tonPowerLost    : TON;
    tonPowerStable  : TON;
    tonStagger      : TON;
    tonFanProof     : TON;
    tonDriveFault   : TON;
    tonLeak         : TON;
    tonSupplyHigh   : TON;
    tonFilter       : TON;
    tonSensor       : TON;
    rtReset         : R_TRIG;
    fbValvePI       : FB_PI;
END_VAR
(* 1. Supply qualification: dips up to 1 s are ridden through *)
tonPowerLost(IN := NOT xPowerOk, PT := T#1S);
tonPowerStable(IN := xPowerOk, PT := T#5S);

(* 2. Latched trips, kept through a controller restart *)
rtReset(CLK := xReset);
IF rtReset.Q THEN
    xTripFan := FALSE;
    xTripLeak := FALSE;
    xTripFire := FALSE;
    xCoolingLost := FALSE;
END_IF
tonFanProof(IN := xFanCmd AND xPowerOk AND NOT xFanRunFb, PT := T#10S);
(* The fault relay drops out with the drive supply, so it is only read on a stable supply *)
tonDriveFault(IN := xFanFault AND tonPowerStable.Q, PT := T#1S);
tonLeak(IN := xLeak, PT := T#2S);
IF tonFanProof.Q OR tonDriveFault.Q THEN
    xTripFan := TRUE;
END_IF
IF tonLeak.Q THEN
    xTripLeak := TRUE;
END_IF
IF xFireStop THEN
    xTripFire := TRUE;
END_IF

(* 3. Sensor validation *)
tonSensor(IN := (rSupplyTemp < 2.0) OR (rSupplyTemp > 60.0), PT := T#2S);
xAlmSensor := tonSensor.Q;

(* 4. State machine *)
IF xTripFan OR xTripLeak OR xTripFire THEN
    iState := TRIPPED;
ELSIF tonPowerLost.Q THEN
    iState := POWER_LOSS;
END_IF

tonStagger(IN := iState = RESTART_DELAY, PT := INT_TO_TIME((iUnitID - 1) * 5000));

CASE iState OF
    0:  (* OFF *)
        IF xEnable THEN
            iState := STANDBY;
        END_IF
    1:  (* STANDBY *)
        rValveHold := 50.0;
        IF NOT xEnable THEN
            iState := OFF;
        ELSIF xRunRequest OR xManual THEN
            iState := STARTING;
        END_IF
    2:  (* STARTING *)
        IF NOT xEnable THEN
            iState := OFF;
        ELSIF xFanRunFb THEN
            iState := RUNNING;
        END_IF
    3:  (* RUNNING *)
        IF NOT xEnable THEN
            iState := OFF;
        ELSIF NOT (xRunRequest OR xManual) THEN
            iState := STANDBY;
        END_IF
    4:  (* POWER_LOSS *)
        IF tonPowerStable.Q THEN
            iState := RESTART_DELAY;
        END_IF
    5:  (* RESTART_DELAY *)
        IF tonStagger.Q THEN
            IF xEnable AND (xRunRequest OR xManual) THEN
                iState := STARTING;
            ELSE
                iState := STANDBY;
            END_IF
        END_IF
    9:  (* TRIPPED *)
        IF NOT (xTripFan OR xTripLeak OR xTripFire) THEN
            iState := OFF;
        END_IF
END_CASE

(* 5. Fan *)
xFanCmd := (iState = STARTING) OR (iState = RUNNING);
IF NOT xFanCmd THEN
    rFanSpeed := 0.0;
ELSIF iState = STARTING THEN
    rFanSpeed := FAN_MIN;
ELSIF xManual THEN
    rFanSpeed := LIMIT(FAN_MIN, rManFan, 100.0);
ELSE
    rFanSpeed := LIMIT(rFanSpeed - FAN_RAMP * rCycle, LIMIT(FAN_MIN, rFanRef, 100.0), rFanSpeed + FAN_RAMP * rCycle);
END_IF

(* 6. Chilled water valve. The hold value is kept through a power event for a bumpless restart *)
fbValvePI(xEnable := (iState = RUNNING) AND NOT xAlmSensor AND NOT xManual,
          rError := rSupplyTemp - rSupplySP, rKp := 3.0, rTi := 40.0,
          rOutMin := 0.0, rOutMax := 100.0, rPreload := rValveHold, rCycle := rCycle);
IF iState = RUNNING THEN
    IF xManual THEN
        rValve := LIMIT(0.0, rManValve, 100.0);
    ELSIF xAlmSensor THEN
        rValve := 100.0;    (* fail to full cooling *)
    ELSE
        rValve := fbValvePI.rOut;
        rValveHold := rValve;
    END_IF
ELSIF (iState = STARTING) OR (iState = POWER_LOSS) OR (iState = RESTART_DELAY) THEN
    rValve := rValveHold;
ELSE
    rValve := 0.0;
END_IF

(* 7. Status and alarms *)
tonSupplyHigh(IN := (iState = RUNNING) AND NOT xAlmSensor AND (rSupplyTemp > rSupplySP + 4.0), PT := T#120S);
tonFilter(IN := rFilterDP > 250.0, PT := T#10S);
xAlmSupplyHigh := tonSupplyHigh.Q;
IF xAlmSupplyHigh THEN
    xCoolingLost := TRUE;
END_IF
xDegraded := xCoolingLost;
xAlmFilter := tonFilter.Q;
xAlmFan := xTripFan;
xAlmLeak := xTripLeak;
xAlmFire := xTripFire;
xAlmPower := iState = POWER_LOSS;
xPowerEvent := (iState = POWER_LOSS) OR (iState = RESTART_DELAY);
xAvailable := xEnable AND (iState <> TRIPPED) AND (iState <> POWER_LOSS);
