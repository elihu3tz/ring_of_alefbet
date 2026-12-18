import itertools
import unittest
from ma_k3idle import project

HEADER = ".SUBCKT K3IDLE input verify unknown idle\n.ENDS K3IDLE\n"

class Projection(unittest.TestCase):
    def test_truth_table_is_modeled_only(self):
        triples = list(itertools.product(("lo", "hi"), repeat=3))
        body = "\n".join(f"X{i:02} {' '.join(t)} idle{i:02} K3IDLE" for i,t in enumerate(triples))
        result = project((HEADER + body).encode())
        self.assertEqual([r["modeled_idle"] for r in result["rows"]],
                         ["T","T","T","T","T","T","F","T"])
        self.assertTrue(all(r["observed_idle"] == "U" for r in result["rows"]))
        self.assertFalse(result["wake_dispatched"])

    def test_preserve_identity_and_comments(self):
        result = project((HEADER +
            "X00 hi lo hi idle00 K3IDLE\nX04 lo lo lo idle04 K3IDLE ; ג (register)\n").encode())
        self.assertEqual([(r["instance"], r["output"], r["label"]) for r in result["rows"]],
                         [("X00","idle00",None),("X04","idle04","ג (register)")])

    def test_unbound_signal_not_assumed_low(self):
        row = project((HEADER + "X00 wire hi lo idle00 K3IDLE\n").encode())["rows"][0]
        self.assertEqual(row["modeled_idle"], "U")

    def test_duplicate_and_excerpt_fail(self):
        base = HEADER + "X00 lo lo lo idle00 K3IDLE\n"
        for suffix in ("...\n", "X01 lo lo lo idle00 K3IDLE\n"):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                project((base + suffix).encode())

if __name__ == "__main__":
    unittest.main()
