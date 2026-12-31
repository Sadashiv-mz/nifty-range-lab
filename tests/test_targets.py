import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd

from target_conditions import conditions, eligible_reversion, fit, targets, returns, features


class TargetTests(unittest.TestCase):
    def test_last_close_and_boundary(self):
        bars = np.array([[104, 104, 100, 102]]*3 + [[104, 104, 100, 101]])
        flags = conditions(bars, 2, 103, "failed", -1, 165, 94, 102, 2, 1, 3, -1, 103)
        self.assertFalse(flags["before_noon"])
        self.assertFalse(flags["atr_rising"])
        self.assertFalse(flags["confirmed"])
        for key in ("body_half", "outer_quarter", "width_le_4", "push_aligned", "hour_aligned",
                    "day_aligned", "visits_ge_3", "stop_near"):
            self.assertTrue(flags[key], key)

    def test_future_prices_do_not_enter_features(self):
        bars = np.array([[103., 104., 98., 101.]] * 25)
        d = SimpleNamespace(a=bars, base=[0], atr=np.ones(25), spot=np.ones((1, 375, 4))*103)
        z = SimpleNamespace(day=0, minute=60, source="failed", high=102., low=95., atr=2.,
                            price=101., side=-1, risk=4., nl=1, nh=3, push=-2.)
        before = features(d, z)
        bars[4:] = 9999
        d.atr[4:] = 500.
        d.spot[:, 60:] = 0.
        z.price, z.risk = 100., 5.
        self.assertEqual(before, features(d, z))

    def test_small_branch_and_tie(self):
        t = pd.DataFrame({"R3": np.zeros(40), "R6": [1.]*20+[-1.]*20})
        flags = pd.DataFrame({"small": t.index < 19})
        self.assertEqual(fit(t, flags)[0], "fixed3")
        flags["balanced"] = t.index < 20
        self.assertEqual(fit(t, flags)[0], "balanced_yes6")
        t.loc[23:, "R6"] = 0.
        self.assertFalse(any(r[2] for r in fit(t, flags)[1][2:]))

    def test_composite(self):
        flags = pd.DataFrame({"confirmed": [True, False, False], "push_aligned": [False, True, False]})
        t = pd.DataFrame({f"R{k}": [k]*3 for k in (2, 3, 6)})
        choice = targets("exploratory", flags)
        self.assertEqual(returns(t, choice).tolist(), [6, 6, 3])
        choice.iloc[0] = 2
        self.assertEqual(returns(t, choice).tolist(), [2, 6, 3])

    def test_inside_and_before_midpoint(self):
        for side in (1, -1):
            for price in (98, 100, 102, 104, 106):
                z = SimpleNamespace(low=98, high=106, price=price, side=side)
                self.assertEqual(eligible_reversion(z), price == 102-2*side)
