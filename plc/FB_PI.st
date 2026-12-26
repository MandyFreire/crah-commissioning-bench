FUNCTION_BLOCK FB_PI
VAR_INPUT
    xEnable     : BOOL;
    rError      : REAL;   (* positive error raises the output *)
    rKp         : REAL;
    rTi         : REAL;   (* s *)
    rOutMin     : REAL;
    rOutMax     : REAL;
    rPreload    : REAL;   (* output tracked while disabled *)
    rCycle      : REAL;   (* s *)
END_VAR
VAR_OUTPUT
    rOut        : REAL;
END_VAR
VAR
    rInt        : REAL;
    rRaw        : REAL;
END_VAR
IF NOT xEnable THEN
    rInt := LIMIT(rOutMin, rPreload, rOutMax);
    rOut := rInt;
ELSE
    rRaw := rKp * rError + rInt;
    (* Anti-windup: stop integrating in the direction of saturation *)
    IF NOT ((rRaw >= rOutMax AND rError > 0.0) OR (rRaw <= rOutMin AND rError < 0.0)) THEN
        rInt := rInt + rKp * rError * rCycle / rTi;
    END_IF
    rOut := LIMIT(rOutMin, rKp * rError + rInt, rOutMax);
END_IF
