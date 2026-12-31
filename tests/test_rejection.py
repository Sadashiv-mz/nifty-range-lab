import unittest
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd

from combine_setups import Signal
from lab import Box
from rejection_study import choose, evaluate, first_upper, flags, screen


class RejectionTests(unittest.TestCase):
    def setUp(self):
        self.floor=Signal(0,"2020-04-01",30,"failed",1,105,96,104,100,130,1.)
        self.box=Box(0,0,100,130,4,1,3,2)

    def test_no_entry_price_in_flags(self):
        bars=np.array([[102.,103.,98.,99.],[99.,105.,98.,104.]])
        f=flags(self.floor,self.box,bars,102.)
        self.assertFalse(f["immediate"])
        self.assertTrue(all(val for key,val in f.items() if key!="immediate"))
        self.assertEqual(f,flags(replace(self.floor,price=120),self.box,bars,102.))
        self.assertTrue(flags(self.floor,self.box,bars[1:],102.)["immediate"])

    def test_rejected_floor_frees_later_breakout(self):
        bo=replace(self.floor,minute=60,family="breakout",side=-1)
        events=[self.floor,bo]
        fs={self.floor.date:{"top_quarter":True}}
        self.assertEqual(screen(events,fs,"top_quarter_yes")[0][0],self.floor)
        self.assertEqual(screen(events,fs,"top_quarter_no")[0][0],bo)

    def test_control_uses_first_close_only(self):
        f=np.full((1,375,4),110.)
        b=np.full((1,25,4),110.)
        b[0,0]=[110,133,109,131]
        d=SimpleNamespace(spot=f,bars={15:b},dates=["2020-04-01"])
        self.assertEqual(first_upper(d,self.box)[1],"outside")
        b[0,1]=[131,132,121,122]
        self.assertEqual(first_upper(d,self.box)[1],"outside")
        b[0,0,3]=128.
        self.assertEqual(first_upper(d,self.box)[1],"inside")
        b[0,0,2]=99.
        self.assertIsNone(first_upper(d,self.box))

    def test_ambiguous_minute_and_gap(self):
        f=np.full((1,375,4),105.)
        d=SimpleNamespace(spot=f)
        f[0,30]=[105,119,92,110]
        self.assertEqual(evaluate(d,self.floor,1)["r"],-1)
        f[0,30]=[94,97,92,96]
        self.assertAlmostEqual(evaluate(d,self.floor,1)["r"],-11/9)

    def test_year_cutoff_and_minimum_group_size(self):
        def sample(n,r,future):
            return pd.DataFrame(dict(date=["2020-02-01"]*n+["2025-03-02"],
                                     setup=["floor"]*(n+1),r=[r]*n+[future]))
        runs={"all":sample(50,0,999),"none":sample(0,0,999),
              "thin":sample(19,100,999),"eligible":sample(20,1,-999)}
        self.assertEqual(choose(runs,"2024")[0],"eligible")
        self.assertEqual(choose(runs,"2025")[0],"thin")
