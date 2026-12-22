import itertools
import random
import unittest
from pathlib import Path

from src.algorithms import bat_algorithm, hill_climbing
from src.core.problem import TSPProblem


def random_problem(n, seed=1):
    rng = random.Random(seed)
    return TSPProblem([(rng.random() * 100, rng.random() * 100) for _ in range(n)])


class AlgorithmTest(unittest.TestCase):
    def check(self, problem, result):
        self.assertTrue(result.feasible)
        self.assertAlmostEqual(result.cost, problem.cost(result.solution))
        self.assertEqual(result.history, sorted(result.history, reverse=True))

    def test_edge_files(self):
        for path in Path("data/edge").glob("*.json"):
            problem = TSPProblem.load(path)
            for module in (hill_climbing, bat_algorithm):
                self.check(problem, module.solve(problem))

    def test_variants_and_moves(self):
        problem = random_problem(12)
        for variant in hill_climbing.VARIANTS:
            for move in ("two_opt", "swap", "insert"):
                self.check(problem, hill_climbing.solve(problem, variant=variant, move=move))

    def test_reproducible(self):
        problem = random_problem(20)
        for module in (hill_climbing, bat_algorithm):
            self.assertEqual(module.solve(problem, seed=3).solution,
                             module.solve(problem, seed=3).solution)

    def test_matches_brute_force(self):
        problem = random_problem(8)
        best = min(problem.cost([0, *p]) for p in itertools.permutations(range(1, 8)))
        self.assertAlmostEqual(hill_climbing.solve(problem, restarts=20).cost, best)


if __name__ == "__main__":
    unittest.main()
