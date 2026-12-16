"""Mô hình bài toán Người du lịch (TSP) đối xứng."""
import math

from .io import read_instance


class TSPProblem:
    def __init__(self, coords, name="tsp", rounded=False):
        self.name = name
        self.coords = list(coords)
        self.n = len(self.coords)
        # Tính sẵn ma trận để không phải khai căn lại trong vòng lặp
        self.matrix = [[self._length(a, b, rounded) for b in self.coords]
                       for a in self.coords]

    @staticmethod
    def _length(a, b, rounded):
        value = math.dist(a, b)
        return int(value + 0.5) if rounded else value

    @classmethod
    def load(cls, path):
        name, coords, rounded = read_instance(path)
        return cls(coords, name, rounded)

    def distance(self, i, j):
        return self.matrix[i][j]

    def cost(self, tour):
        """Độ dài chu trình, tính cả cạnh quay về điểm đầu."""
        return sum(self.matrix[tour[k - 1]][tour[k]] for k in range(len(tour)))

    def is_feasible(self, tour):
        return sorted(tour) == list(range(self.n))

    def random_solution(self, rng):
        tour = list(range(self.n))
        rng.shuffle(tour)
        return tour
