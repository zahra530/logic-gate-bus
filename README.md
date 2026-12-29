# Logic-gate school bus

A first-year university project: a small sensor-driven school bus that steers away from obstacles, built from logic gates rather than a microcontroller program. No code decided anything; the behaviour came out of the wiring.

This repo documents that design properly. It states the rules the bus follows as a decision table, implements them as a gate network, and proves the two agree for every possible sensor reading.

The design is small enough to reason about completely: three sensors, two drive outputs, one buzzer, and a truth table with eight rows. Every decision is a boolean expression, so the gate count and the minimisation are worked through rather than asserted.

## The rules

Three obstacle sensors: left, ahead, right. Two drive outputs, one per wheel, and a buzzer.

| Left | Ahead | Right | Left wheel | Right wheel | Buzzer | What the bus does |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 1 | 1 | 0 | forward |
| 0 | 0 | 1 | 0 | 1 | 0 | turn left |
| 0 | 1 | 0 | 0 | 0 | 1 | stop |
| 0 | 1 | 1 | 0 | 0 | 1 | stop |
| 1 | 0 | 0 | 1 | 0 | 0 | turn right |
| 1 | 0 | 1 | 1 | 1 | 0 | forward |
| 1 | 1 | 0 | 0 | 0 | 1 | stop |
| 1 | 1 | 1 | 0 | 0 | 1 | stop |

Two behaviours are worth pointing at. A single obstacle on one side stops that side's wheel, which turns the bus away from it. Obstacles on both sides with a clear path ahead keeps both wheels running, so the bus drives through the gap instead of stopping at it.

## The gate network

Reading the table, the two drive outputs are the same expression with the sensors swapped:

```
ML = /C . (L + /R)      left wheel
MR = /C . (/L + R)      right wheel
B  = C                  buzzer
```

Seven gates: three inverters (L, C and R are each needed inverted), two OR gates and two AND gates. The buzzer is the front sensor on a wire, no gate at all.

`design/gates.py` builds exactly that. `design/decision_table.py` holds the rules as a table instead. The tests check the two against each other for all eight sensor combinations, and check the simplified expressions against an unsimplified sum-of-products written straight off the truth table. Three independent descriptions of one behaviour, and they have to agree.

## Why it is worth building this way

The interesting part of the project was not the driving. It was that the behaviour had to be decided before anything was wired: with no code to patch, every rule has to be a boolean expression, and every boolean expression has to be checked against a table you wrote by hand. That is the same discipline an FPGA or a safety circuit needs, and it is much easier to see in a toy than in a datasheet.

It also shows its own limits honestly:

- **No reverse.** The design has two forward outputs and no reverse output, so a bus that meets something head on can only stop and buzz. Nothing backs it out.
- **No memory.** Every decision depends only on the sensors at that instant. There is no state, so it cannot remember that it was blocked a second ago.
- **No sensor checking.** A front sensor stuck at 0 makes the bus drive on and the buzzer silent, and the logic has no way to know. A bumper switch feeding the same stop line is the fix.

## Run it

```bash
python3 -m unittest discover -s tests -v
```

Fifteen tests, no dependencies, nothing to install. They cover the gate primitives, every one of the eight sensor combinations against the decision table, the equivalence of the simplified and unsimplified algebra, the two steering cases, the gap case, and the limits above written down as tests (no reverse output, buzzer only for something ahead, a stuck front sensor going unnoticed).

## Files

| Path | What it is |
| --- | --- |
| `design/gates.py` | the gate network and its primitives |
| `design/decision_table.py` | the rules as a table, written independently |
| `tests/test_design.py` | exhaustive equivalence and behaviour tests |
| `docs/how-it-works.md` | the minimisation worked through, and the wiring the logic implies |
