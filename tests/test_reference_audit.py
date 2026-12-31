import unittest
from unittest.mock import patch
import numpy as np

from reelmachine.reference_audit import identify
from reelmachine.shot_guard import check


class TestAudit(unittest.TestCase):
    def test_reference_paths(self):
        self.assertEqual(identify("https://www.instagram.com/p/Dg3B-qYzMXw/?igsh=x"), ("instagram","Dg3B-qYzMXw"))
        self.assertEqual(identify("https://in.pinterest.com/pin/123/"), ("pinterest","123"))
        for bad in ["https://www.instagram.com.example.com/p/abc/", "https://in.pinterest.com/pin/../test"]:
            with self.assertRaises(ValueError):
                identify(bad)

    def test_repeat(self):
        a = dict(source="hands",angle="overhead",seconds=0,stop_frame=30)
        b = dict(source="ear",angle="profile",seconds=1,stop_frame=60)
        timeline = dict(distinct_shots=True, edits=[a,b])
        self.assertTrue(check(timeline)["ok"])
        for change in [dict(source="HANDS"),dict(angle="Overhead"),dict(angle="")]:
            self.assertFalse(check(dict(edits=[a,dict(b,**change)]))["ok"])
        g = np.arange(108*192,dtype=np.uint8)
        with patch("reelmachine.quality._gray", return_value=g):
            self.assertFalse(check(timeline,"renamed.mp4")["ok"])
        with patch("reelmachine.quality._gray", side_effect=[g]*3+[255-g]*3):
            self.assertTrue(check(timeline,"fresh.mp4")["ok"])
