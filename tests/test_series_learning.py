import unittest
from unittest.mock import patch
from reelmachine import learning, decide, routes


class SeriesTests(unittest.TestCase):
    def setUp(self):
        self.posts = [dict(post_id=f"{rid}-{i}", status="published", format="dialogue_comedy",
                           route_id=rid, views=1000, dms=dms, age_hours=49)
                      for rid,dms in [('R3',1), ('R4',20)] for i in range(3)]
        self.catalog = routes.load_routes()

    def test_scoped(self):
        base = decide.decide('comedy', routes_list=self.catalog)
        self.assertNotIn('R15', [r['route_id'] for r in base['evaluated_routes']])
        for tag, concept, rid in [('cake-case-3d','comedy','R15'), ('cake-case-studio','product montage','R16')]:
            d = decide.decide(concept, ref_dna=[tag], routes_list=self.catalog)
            self.assertEqual(d['primary_route']['route_id'],rid)
            with self.assertRaises(ValueError):
                decide.decide(concept, routes_list=[dict(r,status='unavailable') for r in self.catalog])

    def test_data(self):
        self.assertEqual(learning.route_signals(self.posts[:-1]*2),{})
        for key,val in [('age_hours',20),('status','draft'),('views',0),('views',float('nan'))]:
            self.assertFalse(learning.route_signals(self.posts[:-1]+[dict(self.posts[-1],**{key:val})]))
        signals = learning.route_signals(self.posts)
        self.assertNotIn('authority',signals['dialogue_comedy'])
        self.assertGreater(signals['dialogue_comedy']['leads']['R4']['score'],.5)
        self.assertEqual(signals['dialogue_comedy']['views']['R3']['score'],.5)
        with patch.object(decide,'load_weights',return_value=decide.load_weights()),patch.object(decide,'read_json',return_value={'route_signals':signals}):
            rs = [dict(id=r,name=r) for r in ['R3','R4']]
            d = decide.decide('comedy',routes_list=rs,client='web-wizard')
            self.assertEqual(d['primary_route']['route_id'],'R4')
            self.assertGreater(d['primary_route']['score'],decide.decide('comedy',routes_list=rs)['primary_route']['score'])
            self.assertEqual(decide.decide('tutorial',routes_list=rs,client='web-wizard')['route_signals'],{})
