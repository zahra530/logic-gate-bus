"""A gate-level model of the school bus controller.

The point of this module is that the behaviour is built out of gates, not
if-statements: every decision the bus makes is a boolean expression that can be
wired with 74-series logic or dropped into an FPGA. `evaluate()` runs a sensor
reading through the network.
"""

from __future__ import annotations

from dataclasses import dataclass


# --- primitives -----------------------------------------------------------

def NOT(a: int) -> int:
    return 0 if a else 1


def AND(*inputs: int) -> int:
    return 1 if all(inputs) else 0


def OR(*inputs: int) -> int:
    return 1 if any(inputs) else 0


def NAND(*inputs: int) -> int:
    return NOT(AND(*inputs))


def XOR(a: int, b: int) -> int:
    return 1 if a != b else 0


# --- the network ----------------------------------------------------------
#
# Sensors: L, C, R are 1 when an obstacle is detected on the left, ahead, right.
# Outputs: ML and MR enable the left and right motors, B sounds the buzzer.

@dataclass(frozen=True)
class Netlist:
    left_motor: str
    right_motor: str
    buzzer: str
    gates: int


def left_motor(l: int, c: int, r: int) -> int:
    """Left wheel drives unless something is ahead, or the obstacle is on the right.

    ML = NOT C AND (L OR NOT R)
    """
    return AND(NOT(c), OR(l, NOT(r)))


def right_motor(l: int, c: int, r: int) -> int:
    """Right wheel drives unless something is ahead, or the obstacle is on the left.

    MR = NOT C AND (NOT L OR R)
    """
    return AND(NOT(c), OR(NOT(l), r))


def buzzer(c: int) -> int:
    return c


def evaluate(sensors: tuple[int, int, int]) -> tuple[int, int, int]:
    l, c, r = sensors
    return left_motor(l, c, r), right_motor(l, c, r), buzzer(c)


def build() -> Netlist:
    return Netlist(
        left_motor="ML = /C . (L + /R)",
        right_motor="MR = /C . (/L + R)",
        buzzer="B = C",
        gates=7,   # three inverters (/L, /C, /R), two ORs, two ANDs; the buzzer is a wire
    )


# --- the same behaviour, written as sum-of-products -----------------------
#
# Straight from the truth table, with no simplification at all. If these two
# forms ever disagree, one of them is wrong, and the tests check every input.

def left_motor_sop(l: int, c: int, r: int) -> int:
    terms = [
        AND(NOT(l), NOT(c), NOT(r)),   # nothing anywhere: go
        AND(l, NOT(c), NOT(r)),        # obstacle on the left: steer right
        AND(l, NOT(c), r),             # obstacles both sides: go between them
    ]
    return OR(*terms)


def right_motor_sop(l: int, c: int, r: int) -> int:
    terms = [
        AND(NOT(l), NOT(c), NOT(r)),   # nothing anywhere: go
        AND(NOT(l), NOT(c), r),        # obstacle on the right: steer left
        AND(l, NOT(c), r),             # obstacles both sides: go between them
    ]
    return OR(*terms)
