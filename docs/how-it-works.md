# How the logic works

## From a table to gates

The design starts as a table of what the bus should do for every combination of its three sensors. Three inputs means eight rows, which is small enough to reason about completely, and that is the whole appeal of the project: nothing is hidden in a loop or a library.

The outputs are two drive signals and a buzzer. A wheel is either driven or not; there is no speed control in the logic, so each output is a single bit.

## Minimising

Write the left wheel's rows as a sum of products, one term per row where it is 1:

```
ML = /L./C./R  +  L./C./R  +  L./C.R
```

Group the first two, which differ only in L:

```
ML = /C./R.(/L + L)  +  L./C.R
   = /C./R  +  L./C.R
```

Now factor out /C and notice the remaining term covers both R cases:

```
ML = /C . (/R + L.R)
   = /C . (/R + L)          since /R + L.R = /R + L
```

So `ML = /C . (L + /R)`. The same working for the right wheel, with L and R swapped, gives `MR = /C . (/L + R)`.

That symmetry is the design telling you something: the two sides are the same circuit, wired to opposite sensors. On a board that is two identical gate packages, and a mistake in one is easy to spot against the other.

## Gate count

| Gate | Inputs | Feeds |
| --- | --- | --- |
| NOT | L | both OR gates |
| NOT | C | both AND gates |
| NOT | R | both OR gates |
| OR | L, /R | left AND |
| OR | /L, R | right AND |
| AND | /C, first OR | left wheel |
| AND | /C, second OR | right wheel |

Seven gates, and the buzzer taken directly from the front sensor. On 74-series logic that is one hex inverter package, one quad two-input OR package and one quad two-input AND package, with most of each package spare.

## What that means at the motors

Each output drives one side of the vehicle. With a single wheel per side:

- both outputs high: straight ahead
- left high, right low: the right wheel stops and the bus pivots right
- left low, right high: it pivots left
- both low: stopped

A real chassis needs an H-bridge per motor, because a logic output cannot supply motor current and a stopped motor still needs its driver held in a defined state. The logic's job ends at the driver's enable pins.

## Where the design is weak

The table makes the weaknesses easy to state, which is the useful part.

**It cannot recover.** With no reverse output there is no way to back away from a wall. The bus stops and buzzes until something moves it.

**It has no memory.** Every row of the table depends only on the sensors right now. A momentary gap between two obstacles reads as "drive forward", even if the bus just stopped for something a moment ago, so it can oscillate at a corner.

**It trusts its sensors.** The logic is exactly as good as the three inputs. A front sensor that fails low is indistinguishable from a clear road, and the buzzer stays silent while the bus drives on. That is the failure mode a bumper switch would catch, wired into the same stop line so it does not depend on the sensor being healthy.

## If it were rebuilt

- Add a bumper switch and OR it into the stop condition, so a sensor failure is caught by a different kind of sensor.
- Add a latching stop, so the bus stays stopped once it has hit something rather than resuming as soon as the path looks clear.
- Move it to an FPGA and put the same table in Verilog, which makes the equivalence between table and hardware checkable by simulation rather than by probing pins.
