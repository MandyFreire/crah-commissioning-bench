"""Operator screen with fault buttons. Runs the PLC source live.

    python sim/hmi.py [speed]      then open http://localhost:8080
"""
import json
import sys
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from st_runtime import Machine  # noqa: E402

LOCK = threading.Lock()
FLAGS = {"xUtilityOk", "xGenFail", "xFireInject", "xChillerFail"}
UNIT_FLAGS = {"axFeederOpen", "axFanSeized", "axDriveFault", "axLeakInject", "axSensorFail", "axValveStuck"}
STATES = {0: "Off", 1: "Standby", 2: "Starting", 3: "Running", 4: "Power loss", 5: "Restart delay", 9: "Tripped"}
machine = Machine()
HISTORY = deque(maxlen=301)   # one sample per simulated second
for n in (1, 2, 3):
    machine.io.axEnable[n] = True


def scan():
    machine.scan()
    if round(machine.t * 10) % 10 == 0:
        HISTORY.append((round(machine.t), round(machine.sim.rColdAisle, 2)))


def loop(speed):
    due = time.monotonic()
    while True:
        with LOCK:
            scan()
        due += 0.1 / speed
        time.sleep(max(0, due - time.monotonic()))


def snapshot():
    m, s = machine, machine.sim
    units = []
    for i in (1, 2, 3):
        u = m.ctrl.fbUnit[i]
        alarms = [text for flag, text in ((u.xAlmFan, "Fan failure"), (u.xAlmLeak, "Leak"), (u.xAlmFire, "Fire stop"),
                                          (u.xAlmSensor, "Sensor"), (u.xAlmSupplyHigh or u.xDegraded, "No cooling"),
                                          (u.xAlmPower, "Power")) if flag]
        units.append(dict(state=STATES[u.iState], fan=s.arFanActual[i], valve=s.arValveActual[i],
                          supply=m.io.arSupplyTemp[i], alarms=alarms, flags={f: getattr(s, f)[i] for f in UNIT_FLAGS}))
    return dict(t=m.t, cold=s.rColdAisle, hot=s.rHotAisle, chw=s.rChwSupply, dp=m.io.rFloorPressure, load=s.rITLoad,
                source={0: "None", 1: "Utility", 2: "Generator"}[s.iSource], chiller=s.xChillerOn,
                recovery=m.ctrl.fbGroup.xRecovery, history=list(HISTORY), units=units, flags={f: getattr(s, f) for f in FLAGS})


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/state":
            with LOCK:
                data = snapshot()
            self.reply(json.dumps(data).encode(), "application/json")
        else:
            self.reply((Path(__file__).parent / "hmi.html").read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        cmd = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        name, unit = cmd["name"], cmd.get("unit")
        with LOCK:
            s = machine.sim
            if name in FLAGS:
                setattr(s, name, not getattr(s, name))
            elif name in UNIT_FLAGS and unit in (1, 2, 3):
                getattr(s, name)[unit] = not getattr(s, name)[unit]
            elif name == "reset":
                machine.io.xReset = True
                machine.scan()
                machine.io.xReset = False
            elif name == "load":
                s.rITLoad = min(400.0, max(50.0, float(cmd["value"])))
        self.reply(b"{}", "application/json")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    for _ in range(12000):   # start from settled operation
        scan()
    threading.Thread(target=loop, args=(speed,), daemon=True).start()
    print("http://localhost:8080")
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
