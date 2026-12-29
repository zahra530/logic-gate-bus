"""The rules the bus follows, written as a table rather than as gates.

This is the specification the gate network is checked against. It is
deliberately written the other way round, as a lookup of what should happen,
so that a mistake in the algebra shows up as a disagreement instead of being
copied into both.
"""

from __future__ import annotations

FORWARD = "forward"
TURN_LEFT = "turn left"
TURN_RIGHT = "turn right"
STOP = "stop"

RULES: dict[tuple[int, int, int], tuple[str, int]] = {
    # (left, ahead, right) -> (action, buzzer)
    (0, 0, 0): (FORWARD, 0),        # clear road
    (1, 0, 0): (TURN_RIGHT, 0),     # something on the left: steer away from it
    (0, 0, 1): (TURN_LEFT, 0),      # something on the right: steer away from it
    (1, 0, 1): (FORWARD, 0),        # a gap between two obstacles: drive through it
    (0, 1, 0): (STOP, 1),           # something ahead: stop, and sound the buzzer
    (1, 1, 0): (STOP, 1),
    (0, 1, 1): (STOP, 1),
    (1, 1, 1): (STOP, 1),
}

MOTORS = {
    FORWARD: (1, 1),
    TURN_LEFT: (0, 1),
    TURN_RIGHT: (1, 0),
    STOP: (0, 0),
}


def expected(sensors: tuple[int, int, int]) -> tuple[int, int, int]:
    """Motor-left, motor-right and buzzer for a sensor reading."""
    action, buzzer = RULES[sensors]
    left, right = MOTORS[action]
    return left, right, buzzer


def table() -> list[tuple[tuple[int, int, int], str, int, tuple[int, int]]]:
    return [(sensors, action, buzzer, MOTORS[action])
            for sensors, (action, buzzer) in RULES.items()]
