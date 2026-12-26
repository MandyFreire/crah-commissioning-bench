# What each level covers here

Level boundaries [vary between specifications](https://archdesk.com/blog/data-center-commissioning-levels), so they must be agreed in the commissioning plan. This project uses the following split.

| Level | Scope | In this project |
|---|---|---|
| 1 | Factory acceptance | Controller logic executed. Physical checks written, not executed |
| 2 | Delivery and installation | Written, not executed |
| 3 | Pre-functional: each device alone | Executed in the simulator |
| 4 | Functional: the CRAH group, including its own power loss | Executed in the simulator |
| 5 | Integrated: utility, generator, transfer switch, chilled water and CRAHs | Executed in the simulator |

A script moves to the next level only when the level before it has no open item that affects it. In this project that rule applies to the simulated scope only.
