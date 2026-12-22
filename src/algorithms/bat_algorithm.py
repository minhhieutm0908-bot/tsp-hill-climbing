"""Bat Algorithm rời rạc cho TSP (người phụ trách: Hưng).

Vị trí = chu trình. Vận tốc = số bước 2-opt đưa dơi tiến về lời giải tốt nhất.
Tìm cục bộ = MỘT biến đổi ngẫu nhiên quanh lời giải tốt nhất (không phải leo đồi).
"""
import math
import random
import time

from ..core import neighbors as nb
from ..core.result import Result


def _missing_edges(tour, target):
    """Các cạnh có trong target nhưng chưa có trong tour."""
    edges = {frozenset((tour[k - 1], tour[k])) for k in range(len(tour))}
    pairs = ((target[k - 1], target[k]) for k in range(len(target)))
    return [p for p in pairs if frozenset(p) not in edges]


def _move_towards(tour, target, steps, rng):
    """Mỗi bước dùng 2-opt để tạo thêm một cạnh giống target."""
    for _ in range(steps):
        missing = _missing_edges(tour, target)
        if not missing:
            break
        a, b = rng.choice(missing)
        i, j = sorted((tour.index(a), tour.index(b)))
        tour = nb.two_opt(tour, i + 1, j)
    return tour


def solve(problem, *, seed=0, time_limit_s=60, on_progress=None,
          n_bats=20, iterations=1000, f_min=0.0, f_max=1.0, loudness=0.9,
          pulse_rate=0.5, alpha=0.95, gamma=0.1, max_velocity=5) -> Result:
    if n_bats < 1 or iterations < 0:
        raise ValueError("Tham số Bat Algorithm không hợp lệ")
    rng = random.Random(seed)
    start = time.perf_counter()
    bats = [problem.random_solution(rng) for _ in range(n_bats)]
    costs = [problem.cost(t) for t in bats]
    velocity = [0.0] * n_bats
    loud = [loudness] * n_bats
    rate = [pulse_rate] * n_bats
    k = min(range(n_bats), key=costs.__getitem__)
    best_tour, best_cost = bats[k], costs[k]
    evaluations, history = n_bats, [best_cost]
    if on_progress:
        on_progress(0, best_cost, best_tour)

    for t in range(1, iterations + 1):
        if time.perf_counter() - start > time_limit_s:
            break
        for i in range(n_bats):
            frequency = f_min + (f_max - f_min) * rng.random()
            missing = len(_missing_edges(bats[i], best_tour))
            steps = max(1, min(max_velocity, round(velocity[i] + frequency * missing)))
            velocity[i] = steps * rng.random()  # quán tính cho vòng sau
            candidate = _move_towards(bats[i], best_tour, steps, rng)
            if rng.random() > rate[i]:
                candidate = nb.random_neighbor(best_tour, rng, "two_opt")
            cost = problem.cost(candidate)
            evaluations += 1
            if cost < costs[i] and rng.random() < loud[i]:
                bats[i], costs[i] = candidate, cost
                loud[i] *= alpha
                rate[i] = pulse_rate * (1 - math.exp(-gamma * t))
            if cost < best_cost - 1e-9:
                best_tour, best_cost = candidate, cost
                if on_progress:
                    on_progress(t, best_cost, best_tour)
        history.append(best_cost)
    return Result(best_tour, best_cost, problem.is_feasible(best_tour),
                  time.perf_counter() - start, evaluations, history)
