import unittest
from dataclasses import replace

from combine_setups import MODES, Signal, plan, route


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.bo = Signal(1, "2020-04-01", 75, "breakout", 1, 105, 98, 104, 85, 100, 1.)
        self.floor = Signal(1, "2020-04-01", 75, "failed", 1, 105, 98, 104, 100, 130, 1.)
        self.ceiling = Signal(1, "2020-04-01", 75, "failed", -1, 105, 112, 106, 80, 110, 1.)

    def test_same_time_never_take_both(self):
        for mode in MODES:
            for failed in (self.floor, self.ceiling):
                for events in ([self.bo, failed], [failed, self.bo]):
                    decisions = list(route(events, mode))
                    self.assertLessEqual(sum(r[-1] == "taken" for r in decisions), 1)
        self.assertEqual([r[-1] for r in route([self.bo,self.ceiling], "primary")],
                         ["opposite_tie", "opposite_tie"])
        self.assertEqual([r[-1] for r in route([self.floor,self.bo], "primary")],
                         ["tie_priority", "taken"])

    def test_first_signal_and_day_reset(self):
        for first, second in [(self.floor, self.bo), (self.bo, self.ceiling)]:
            events = [first, replace(second, minute=90), replace(second, date="2020-04-02")]
            self.assertEqual([r[-1] for r in route(events, "primary")], ["taken","later","taken"])
            self.assertEqual(list(route(events[:1], "primary"))[0], list(route(events, "primary"))[0])

    def test_failed_filter_does_not_lock_day(self):
        events = [replace(self.floor, price=115), replace(self.bo, minute=90)]
        self.assertEqual([r[-1] for r in route(events, "primary")], ["open_location","taken"])

    def test_strict_room_at_close_and_open(self):
        self.assertEqual(plan(self.floor, "strict")[1], "midpoint")
        self.assertEqual(plan(replace(self.floor, close=110), "strict")[1], "signal_filter")
        self.assertEqual(plan(replace(self.floor, price=110), "strict")[1], "open_room")
        self.assertEqual(plan(self.ceiling, "strict")[1], "opposite_edge")

    def test_targets_and_prior_priority(self):
        self.assertEqual(plan(self.bo, "primary")[0], 6)
        self.assertEqual(plan(self.bo, "long2")[0], 2)
        self.assertAlmostEqual(plan(self.floor, "primary")[0], 10/7)
        self.assertAlmostEqual(plan(self.ceiling, "primary")[0], 25/7)
        self.assertEqual(plan(self.ceiling, "add_floor")[0], 3)
        self.assertEqual(plan(replace(self.ceiling, push=-1), "add_floor")[0], 6)
        self.assertEqual([r[-1] for r in route([self.bo,self.ceiling], "prior_dynamic")],
                         ["tie_priority","taken"])
