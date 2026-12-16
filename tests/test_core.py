import random
import tempfile
import unittest
from pathlib import Path

from src.core import neighbors as nb
from src.core.problem import TSPProblem


def random_problem(n, seed=1):
    rng = random.Random(seed)
    return TSPProblem([(rng.random() * 100, rng.random() * 100) for _ in range(n)])


def load_text(text, suffix):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / f"x{suffix}"
        path.write_text(text, encoding="utf-8")
        return TSPProblem.load(path)


class ProblemTest(unittest.TestCase):
    def test_square(self):
        p = TSPProblem([(0, 0), (0, 1), (1, 1), (1, 0)])
        self.assertAlmostEqual(p.cost([0, 1, 2, 3]), 4)

    def test_small_sizes(self):
        for n in range(4):
            p = random_problem(n)
            tour = p.random_solution(random.Random(0))
            self.assertTrue(p.is_feasible(tour))
            self.assertGreaterEqual(p.cost(tour), 0)

    def test_infeasible(self):
        p = random_problem(3)
        self.assertFalse(p.is_feasible([0, 1, 1]))
        self.assertFalse(p.is_feasible([0, 1]))

    def test_tsplib_rounding(self):
        p = load_text("NAME: t\nDIMENSION: 2\nEDGE_WEIGHT_TYPE: EUC_2D\n"
                      "NODE_COORD_SECTION\n1 0 0\n2 1 1\nEOF\n", ".tsp")
        self.assertEqual(p.distance(0, 1), 1)

    def test_bad_files(self):
        for text in ("{", '{"a": 1}', '{"coords": [[1]]}', '{"coords": [["a", 1]]}'):
            with self.assertRaises(ValueError):
                load_text(text, ".json")


class NeighborTest(unittest.TestCase):
    def test_moves_keep_permutation(self):
        p = random_problem(7)
        tour = p.random_solution(random.Random(0))
        original = tour[:]
        for name, move in nb.MOVES.items():
            for i, j in nb.move_indices(p.n, name):
                self.assertTrue(p.is_feasible(move(tour, i, j)))
        self.assertEqual(tour, original)

    def test_delta_matches_full_cost(self):
        for n in range(2, 9):
            p = random_problem(n, seed=n)
            tour = p.random_solution(random.Random(n))
            for i, j in nb.move_indices(n):
                real = p.cost(nb.two_opt(tour, i, j)) - p.cost(tour)
                self.assertAlmostEqual(nb.two_opt_delta(p, tour, i, j), real)


if __name__ == "__main__":
    unittest.main()
