import unittest
from types import SimpleNamespace
import numpy as np
import pandas as pd
from lab import Box, Entry, entries, touches, clusters, outcome
from validate import combine,stats,interval


class SpotChecks(unittest.TestCase):
    def setUp(self):
        self.box=Box(0,0,100,120,8,0,1,3)
        self.minute=np.tile([110.,111.,108.,110.],(375,1))
        self.bars=self.minute[::15].copy()
        self.d=SimpleNamespace(spot=self.minute[None,:,:],bars={15:self.bars[None,:,:]})

    def test_touch_requires_later_close(self):
        lo=np.array([[100,100,101,109,101]],float)
        c=np.array([[112,101,104,109,112]],float)
        self.assertEqual(touches(lo,c,np.array([100]),np.array([20]),.2,1)[0],1)

    def test_cluster(self):
        self.assertEqual(clusters(np.array([[1.,10,11,12,80]]),np.array([2.]),True)[0],11)

    def test_gap_cancel(self):
        self.minute[0,0]=121
        self.bars[0]=[121,123,110,117]
        self.assertIsNone(entries(self.d,self.box,'failed',15))

    def test_failed_same_and_next(self):
        self.bars[0]=[110,125,109,119]
        self.assertEqual(entries(self.d,self.box,'failed',15),Entry(15,-1,110,125,0))
        self.bars[0,3]=124
        self.bars[1]=[124,126,110,115]
        self.assertEqual(entries(self.d,self.box,'failed',15),Entry(30,-1,110,126,0))
        self.bars[1,2]=99
        self.assertIsNone(entries(self.d,self.box,'failed',15))

    def test_retest_confirm(self):
        self.bars[:3]=[[110,124,110,122],[122,124,119,121],[121,126,120,124]]
        self.minute[45,0]=124
        self.assertEqual(entries(self.d,self.box,'breakout',15),Entry(45,1,124,119,0))
        self.bars[2,3]=122
        self.assertIsNone(entries(self.d,self.box,'breakout',15))

    def test_ambiguous_and_gap_stop(self):
        e=Entry(0,1,110,110,120)
        self.minute[3]=[110,125,100,120]
        self.assertEqual(outcome(self.minute,e,8,.5,3)[-1],-1.)
        self.minute[3,0]=102
        self.assertEqual(outcome(self.minute,e,8,.5,3)[-1],-2.)

    def test_limit_entry_no_early_target(self):
        self.minute[1]=[110,121,99,110]
        self.assertIsNone(entries(self.d,self.box,'range',15))
        e=Entry(1,1,100,100,120)
        self.assertEqual(outcome(self.minute,e,8,.5,0)[1],'time')

    def test_ties_and_run_stats(self):
        a=pd.DataFrame({'date':['a','b'],'minute':[15,60],'r':[1,2]})
        b=pd.DataFrame({'date':['a','b'],'minute':[15,15],'r':[-1,-2]})
        self.assertEqual(combine({'f':a,'b':b},['f','b']).r.tolist(),[1,-2])
        s=stats(pd.DataFrame({'r':[2,-1,-1,0,1],'gross':[2,-1,-1,0,1],'risk':[1]*5}))
        self.assertEqual((s['dd'],s['sw'],s['sl'],s['flat']),(2,1,2,1))

    def test_interval_keeps_inactive_months(self):
        np.testing.assert_array_equal(interval(np.zeros(24)),[0.,0.])
