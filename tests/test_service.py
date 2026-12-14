import unittest
from copy import deepcopy
import simulation as s
from controle import incidents, valider, bon


class TestService(unittest.TestCase):
    def setUp(self):
        self.jour = s.data["planDate"]
        self.flux = incidents(s.plan, self.jour)

    def test_reference(self):
        self.assertEqual(
            [(r["lost"], r["waste"], r["score"]) for r in s.stats],
            [
                (197, 341, 1196.95),
                (224, 258, 1071.95),
                (350, 198, 1266.75),
                (166, 325, 1084.8),
            ],
        )
        self.assertEqual(s.stats[3]["service"], 86.26)
        self.assertEqual(s.stats[1]["service"], 81.46)
        self.assertEqual(set(r["d"] for r in s.stats), {1208})

    def test_grain_et_conservation(self):
        cle = lambda a: {tuple(r[:3]): r[6] for r in a}
        for run in s.runs:
            self.assertEqual(len(cle(run)), 588)
            self.assertEqual(cle(run), cle(s.runs[0]))
            for i in range(0, len(run), 21):
                self.assertLessEqual(sum(r[5] for r in run[i : i + 21]), 60)
                for r in run[i : i + 21]:
                    self.assertTrue(r[5] >= 0 and r[5] % 2 == 0)
                    self.assertEqual(r[4] + r[5], r[7] + r[9] + r[10])
                    self.assertEqual(r[6], r[7] + r[8])

    def test_flux_et_filtre(self):
        res = valider(s.plan, self.flux, self.jour, s.cap)
        self.assertEqual([i for i, r in enumerate(res) if r[6]], [0, 4, 8])
        self.assertEqual(len(res), 21)
        self.assertEqual(
            bon(res, "Gare", "Pain artisanal"), [("Gare", "Pain artisanal", 6)]
        )
        self.assertFalse(
            set(tuple(res[i][:2]) for i in [0, 4, 8]) & {(a, b) for a, b, q in bon(res)}
        )

    def test_interdits(self):
        for col, val in [("unite", "kg"), ("colis", 0), ("stock", -1)]:
            f = deepcopy(self.flux)
            f[1][col] = val
            self.assertEqual(valider(s.plan, f, self.jour, s.cap)[1][5], "À vérifier")
        with self.assertRaises(ValueError):
            valider(s.plan, self.flux, self.jour, 1)

    def test_absence_de_fuite(self):
        h = s.Y.copy()
        try:
            avant = s.x(s.start)
            s.Y[s.start :] = 999
            self.assertTrue((s.x(s.start) == avant).all())
        finally:
            s.Y[:] = h
        self.assertTrue(s.valid < s.start < s.N)
