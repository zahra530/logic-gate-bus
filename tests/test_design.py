"""Exhaustive checks: every sensor combination, both forms of the algebra.

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import itertools
import unittest

from design.decision_table import FORWARD, RULES, STOP, TURN_LEFT, TURN_RIGHT, expected
from design.gates import (AND, NOT, OR, XOR, build, buzzer, evaluate, left_motor,
                          left_motor_sop, right_motor, right_motor_sop)

ALL_SENSORS = list(itertools.product((0, 1), repeat=3))


class PrimitiveTests(unittest.TestCase):
    def test_and_or_not(self):
        self.assertEqual(AND(1, 1), 1)
        self.assertEqual(AND(1, 0), 0)
        self.assertEqual(OR(0, 1), 1)
        self.assertEqual(OR(0, 0), 0)
        self.assertEqual(NOT(0), 1)
        self.assertEqual(NOT(1), 0)

    def test_xor_is_only_true_when_inputs_differ(self):
        self.assertEqual(XOR(1, 0), 1)
        self.assertEqual(XOR(1, 1), 0)


class NetworkTests(unittest.TestCase):
    def test_the_network_matches_the_decision_table_for_every_input(self):
        for sensors in ALL_SENSORS:
            with self.subTest(sensors=sensors):
                self.assertEqual(evaluate(sensors), expected(sensors))

    def test_simplified_expression_equals_the_full_sum_of_products(self):
        for l, c, r in ALL_SENSORS:
            with self.subTest(sensors=(l, c, r)):
                self.assertEqual(left_motor(l, c, r), left_motor_sop(l, c, r))
                self.assertEqual(right_motor(l, c, r), right_motor_sop(l, c, r))

    def test_the_bus_never_drives_into_something_ahead(self):
        for l, r in itertools.product((0, 1), repeat=2):
            with self.subTest(sensors=(l, 1, r)):
                self.assertEqual(evaluate((l, 1, r))[:2], (0, 0))

    def test_clear_road_drives_straight(self):
        self.assertEqual(evaluate((0, 0, 0))[:2], (1, 1))

    def test_it_steers_away_from_a_single_obstacle(self):
        self.assertEqual(evaluate((1, 0, 0))[:2], (1, 0))   # left obstacle: left wheel stops
        self.assertEqual(evaluate((0, 0, 1))[:2], (0, 1))   # right obstacle: right wheel stops

    def test_it_drives_through_a_gap(self):
        self.assertEqual(evaluate((1, 0, 1))[:2], (1, 1))

    def test_buzzer_only_sounds_for_something_ahead(self):
        for sensors in ALL_SENSORS:
            with self.subTest(sensors=sensors):
                self.assertEqual(buzzer(sensors[1]), 1 if sensors[1] else 0)

    def test_it_never_reverses(self):
        # this design has no reverse output at all: every output is 0 or 1 of a
        # forward drive, so the bus can only stop, not back up
        for sensors in ALL_SENSORS:
            for output in evaluate(sensors):
                self.assertIn(output, (0, 1))

    def test_a_stuck_front_sensor_silences_the_buzzer(self):
        # with the front sensor stuck at 0 the bus will drive on, and nothing
        # reports it. That is the failure this design cannot detect, and the
        # reason a bumper switch is on the list of next steps.
        for l, r in itertools.product((0, 1), repeat=2):
            self.assertEqual(evaluate((l, 0, r))[2], 0)

    def test_netlist_reports_seven_gates(self):
        # /L, /C, /R, two ORs and two ANDs; the buzzer is the front sensor on a wire
        net = build()
        self.assertEqual(net.gates, 7)
        self.assertIn("ML", net.left_motor)
        self.assertIn("MR", net.right_motor)


class TableTests(unittest.TestCase):
    def test_every_combination_is_covered(self):
        self.assertEqual(len(RULES), 8)

    def test_rules_use_only_the_four_known_actions(self):
        for action, _ in RULES.values():
            self.assertIn(action, (FORWARD, TURN_LEFT, TURN_RIGHT, STOP))

    def test_stop_never_drives_a_motor(self):
        for sensors, (action, _) in RULES.items():
            if action == STOP:
                self.assertEqual(expected(sensors)[:2], (0, 0))


if __name__ == "__main__":
    unittest.main()
