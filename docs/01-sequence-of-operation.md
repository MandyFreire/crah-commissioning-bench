# Sequence of operation

## 1. System

Three chilled water CRAHs cool one data hall with contained aisles. Two are on duty and one is on standby (N+1).

| Item | Value |
|---|---|
| IT load | 300 kW, 25 kg/s of air through the racks |
| Unit airflow | 15 kg/s at 100 % fan speed |
| Chilled water | 450 kW chiller, 10 m³ buffer tank, 14 °C nominal supply |
| Supply | Utility and one generator, open-transition transfer switch |
| On UPS | IT load, controller, valve actuators, chilled water pumps |
| Not on UPS | CRAH fans, chiller |

The values are assumptions chosen for this bench. They do not describe a real site or product.

## 2. Points, per unit

| Point | Type | Meaning |
|---|---|---|
| `axPowerOk` | DI | Phase monitor on the fan supply |
| `axFanRunFb` | DI | Airflow switch |
| `axFanFault` | DI | Drive fault relay. It also signals when the drive has no power |
| `axLeak` | DI | Leak detector |
| `arSupplyTemp` | AI | Supply air temperature |
| `arFilterDP` | AI | Filter pressure drop |
| `axFanCmd`, `arFanSpeed` | DO, AO | Fan start and speed |
| `arValve` | AO | Chilled water valve |

Shared points: fire stop, floor pressure and cold aisle temperature. BMS commands: enable, manual, reset and lead rotation.

## 3. Normal operation

- **Supply temperature.** Each unit moves its valve to hold 22 °C.
- **Floor pressure.** One shared loop sets the speed of all running fans to hold 12 Pa. One loop avoids units fighting each other.
- **Duty and standby.** The group starts the lead unit and the next available one. A failed unit is replaced without operator action.
- **High cold aisle.** Above 27 °C for 30 s, all available units run until the aisle stays below 25 °C for 5 min.

## 4. Unit states

| No. | State | Fan | Valve |
|---|---|---|---|
| 0 | Off | Off | 0 % |
| 1 | Standby | Off | 0 % |
| 2 | Starting | 40 %, waiting for airflow | Held |
| 3 | Running | Group reference, 5 %/s ramp | Temperature control |
| 4 | Power loss | Off | Last value held |
| 5 | Restart delay | Off | Last value held |
| 9 | Tripped | Off | 0 % |

## 5. Loss and return of power

1. A dip of up to 1 s is ridden through. The unit keeps its state.
2. After 1 s without supply the unit goes to *Power loss*. The valve holds its last position because the pumps are on UPS.
3. The supply must be healthy for 5 s before a restart.
4. Units start 5 s apart in unit order, to limit the load step on the generator.
5. The valve controller resumes from the held value.
6. All available units run for 10 min after the event, then the group goes back to two.
7. No reset is needed. Trips that existed before the event stay active, also after a controller restart.

The drive fault relay is ignored until the supply has been healthy for 5 s. Without this, every power loss would look like a drive fault and lock the units out.

## 6. Trips and alarms

| Event | Delay | Action | Reset |
|---|---|---|---|
| No airflow with fan commanded | 10 s | Trip | Manual |
| Drive fault | 1 s | Trip | Manual |
| Leak | 2 s | Trip, valve closed | Manual |
| Fire stop | None | Trip all units | Manual |
| Supply sensor out of range | 2 s | Alarm, valve to 100 % | Automatic |
| Supply air 4 K above setpoint | 120 s | Alarm, unit marked *degraded* | Manual |
| Filter above 250 Pa | 10 s | Alarm only | Automatic |

A degraded unit is dropped only while two healthy units remain. If chilled water fails, every unit is degraded and all keep running.

## 7. Acceptance limits

| Condition | Limit |
|---|---|
| Supply air, steady | 22 ± 1 °C |
| Floor pressure, steady | 12 ± 2 Pa |
| Cold aisle, normal | 18 to 27 °C |
| Cold aisle, power event | Peak 32 °C, back to 27 °C within 5 min |
| Restart | All available units within 30 s of supply return, at least 4 s apart |
