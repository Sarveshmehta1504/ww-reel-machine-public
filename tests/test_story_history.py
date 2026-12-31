import json
import tempfile
import unittest
from pathlib import Path

from reelmachine.novelty import _tokens
from reelmachine.story_history import conflicts


class TestHistory(unittest.TestCase):
    def test_gujarati_and_first_salary_variants(self):
        self.assertIn("ખોવાયો", _tokens("હાર ખોવાયો નહોતો"))
        for line in ("મેં મારી પહેલી કમાણીથી આ હાર લીધો", "પહેલો પગાર આવ્યો, મા",
                     "મારું પ્રથમ વેતન", "મારો પેલો પગાર", "1st salary gift",
                     "Pehli kamai", "pahelo pagar", "First paycheck surprise",
                     "surprise gift with my first salary"):
            script = {"beats": [{"vo":"આજે કંઈક નવું"}, {"vo":line}]}
            self.assertTrue(any("first-salary" in hit for hit in
                                conflicts("krishna-jewellers",script,Path("/new"))))
            self.assertFalse(conflicts("unrelated",script,Path("/new")))

    def test_changed_hook_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            c=root / "clients" / "demo"
            c.mkdir(parents=True)
            (c/"story_history.json").write_text("[]")
            d=root/"runs"/"demo"/"old"
            d.mkdir(parents=True)
            s={"concept_id":"test","beats":[{"vo":"એક નવી વાત તમે સાંભળો"}]}
            (d/"script.json").write_text(json.dumps(s))
            self.assertFalse(conflicts("demo",s,d,root))
            other=root/"new"
            self.assertTrue(conflicts("demo",s,other,root))
            s["beats"]=[{"vo":"આજનો સવાલ અલગ છે"}]
            self.assertTrue(conflicts("demo",s,other,root))
            s["concept_id"]="unique"
            self.assertFalse(conflicts("demo",s,other,root))
