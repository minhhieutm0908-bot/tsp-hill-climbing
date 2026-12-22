"""Hill Climbing cho TSP (người phụ trách: Khang).

Biến thể: steepest (lân cận tốt nhất), first (lân cận tốt hơn đầu tiên),
stochastic (chọn ngẫu nhiên trong các lân cận tốt hơn). Có random-restart.
"""
import random
import time

from ..core import neighbors as nb
from ..core.result import Result

VARIANTS = ("steepest", "first", "stochastic")
EPS = 1e-9  # tránh lặp vô hạn do sai số số thực


def _delta(problem, tour, cost, i, j, move):
    # 2-opt chỉ đổi 2 cạnh nên tính O(1); toán tử khác tính lại cả vòng
    if move == "two_opt":
        return nb.two_opt_delta(problem, tour, i, j)
    return problem.cost(nb.MOVES[move](tour, i, j)) - cost


def _pick_move(problem, tour, cost, rng, variant, move, deadline):
    """Trả về (bước đi tốt hơn hoặc None, số lần đánh giá)."""
    pairs = list(nb.move_indices(len(tour), move))
    if variant != "steepest":
        rng.shuffle(pairs)
    best, better, count = None, [], 0
    for i, j in pairs:
        if count % 256 == 0 and time.perf_counter() > deadline:
            break
        delta = _delta(problem, tour, cost, i, j, move)
        count += 1
        if delta >= -EPS:
            continue
        if variant == "first":
            return (delta, i, j), count
        better.append((delta, i, j))
        if best is None or delta < best[0]:
            best = (delta, i, j)
    if variant == "stochastic" and better:
        return rng.choice(better), count
    return best, count


def solve(problem, *, seed=0, time_limit_s=60, on_progress=None,
          variant="steepest", move="two_opt", restarts=5) -> Result:
    if variant not in VARIANTS or move not in nb.MOVES or restarts < 1:
        raise ValueError("Tham số Hill Climbing không hợp lệ")
    rng = random.Random(seed)
    start = time.perf_counter()
    deadline = start + time_limit_s
    best_tour, best_cost, history, evaluations = None, float("inf"), [], 0

    def record(tour, cost):
        nonlocal best_tour, best_cost
        if cost < best_cost - EPS:
            best_tour, best_cost = tour, cost
            if on_progress:
                on_progress(len(history), best_cost, best_tour)

    for _ in range(restarts):
        tour = problem.random_solution(rng)
        cost = problem.cost(tour)
        evaluations += 1
        record(tour, cost)
        while time.perf_counter() <= deadline:
            step, count = _pick_move(problem, tour, cost, rng, variant, move, deadline)
            evaluations += count
            if step is None:  # cực trị địa phương: khởi động lại
                break
            delta, i, j = step
            tour, cost = nb.MOVES[move](tour, i, j), cost + delta
            record(tour, cost)
            history.append(best_cost)
        if time.perf_counter() > deadline:
            break
    history.append(best_cost)
    return Result(best_tour, problem.cost(best_tour), problem.is_feasible(best_tour),
                  time.perf_counter() - start, evaluations, history)
