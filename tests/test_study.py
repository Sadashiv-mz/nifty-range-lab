import unittest
import numpy as np

from study import Bar, Box, detect, visits, signal, replay
from range_audit import shape


class RangeTests(unittest.TestCase):
    def setUp(self):
        # Fictional 15-minute bars from the interactive example.
        self.bars = []
        o = 24845
        for c,h,l in [
            (24905,24918,24834),(24970,24983,24896),(25052,25062,24960),(25088,25147,25041),
            (25048,25096,25040),(25009,25058,24996),(25036,25047,25006),(25074,25081,25028),
            (25092,25104,25065),(25057,25095,25046),(25012,25064,25004),(25055,25065,25011),
            (25082,25100,25048),(25050,25088,25042),(25018,25058,25000),(25034,25045,25015),
            (25060,25068,25024),(25024,25070,25014),(25018,25032,24978),(25020,25050,25015)
        ]:
            self.bars.append(Bar(o,h,l,c))
            o = c

    def test_example_and_no_future_leak(self):
        b = detect(self.bars[:17])
        self.assertIsNone(detect(self.bars[:16]))
        self.assertEqual((b.floor,b.ceiling,b.lows),(25000,25100,(1,6,10)))
        self.assertEqual(b,detect(self.bars))
        self.assertEqual(signal(self.bars,b),('same candle',(19,1,24977)))

    def test_adjacent_bars_are_one_visit(self):
        near = Bar(5,10,1,6)
        away = Bar(6,70,6,60)
        self.assertEqual(visits([near,near,near,away,near],0,100,10,True),(0,))

    def test_no_entry_at_end(self):
        self.assertEqual(signal(self.bars[:-1],detect(self.bars))[0],'no entry')

    def test_short_next_bar(self):
        b = Box(0,0,10,20,(),(1,4,8),3)
        bars = [Bar(18,24,17,23),Bar(23,25,16,19),Bar(18,19,15,16)]
        self.assertEqual(signal(bars,b),('next candle',(2,-1,26)))

    def test_both_edges_or_wrong_edge(self):
        b = Box(0,0,10,20,(),(1,4,8),3)
        self.assertEqual(signal([Bar(15,21,9,17)],b)[0],'ambiguous or gap')
        self.assertEqual(signal([Bar(15,16,9,11)],b)[0],'opposite edge')

    def test_ambiguous_minute_and_gap(self):
        self.assertEqual(replay(np.array([[10,14,8,12]]),(0,1,9))['r'],-1)
        self.assertEqual(replay(np.array([[10,10,10,10],[7,9,6,7]]),(0,1,9))['r'],-3)
        self.assertEqual(replay(np.array([[10,11,4,7]]),(0,-1,12))['r'],3)

    def test_no_signal_before_confirmation(self):
        self.assertEqual(signal(self.bars[:17],detect(self.bars[:17])),('no breach',None))

    def test_shape_independent_of_push(self):
        self.bars[0] = Bar(24900,24918,24834,24905)
        self.assertIsNone(detect(self.bars[:17]))
        b = shape(self.bars,17)
        self.assertEqual((b.floor,b.ceiling,b.lows),(25000,25100,(1,6,10)))
