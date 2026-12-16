"""Toán tử lân cận dùng chung cho Hill Climbing và Bat Algorithm.

Mọi hàm đều trả về chu trình MỚI, không sửa chu trình đầu vào.
"""
from itertools import combinations, permutations


def swap(tour, i, j):
    """Đổi chỗ hai thành phố ở vị trí i và j."""
    new = tour[:]
    new[i], new[j] = new[j], new[i]
    return new


def insert(tour, i, j):
    """Nhấc thành phố ở vị trí i, chèn vào vị trí j."""
    new = tour[:]
    new.insert(j, new.pop(i))
    return new


def two_opt(tour, i, j):
    """Đảo ngược đoạn từ i đến j (gồm cả hai đầu)."""
    i, j = sorted((i, j))
    return tour[:i] + tour[i:j + 1][::-1] + tour[j + 1:]


def two_opt_delta(problem, tour, i, j):
    """Độ thay đổi độ dài khi two_opt(i, j), tính trong O(1). Âm là tốt hơn."""
    i, j = sorted((i, j))
    n = len(tour)
    if i == j or j - i + 1 == n:
        return 0  # đảo cả vòng thì chu trình không đổi
    a, b, c, d = tour[i - 1], tour[i], tour[j], tour[(j + 1) % n]
    dist = problem.distance
    return dist(a, c) + dist(b, d) - dist(a, b) - dist(c, d)


MOVES = {"swap": swap, "insert": insert, "two_opt": two_opt}


def move_indices(n, move="two_opt"):
    """Sinh mọi cặp (i, j) của một toán tử."""
    if move not in MOVES:
        raise ValueError(f"Toán tử không tồn tại: {move}")
    # insert có hướng: (i, j) khác (j, i)
    pairs = permutations if move == "insert" else combinations
    return pairs(range(n), 2)


def random_neighbor(tour, rng, move="two_opt"):
    """Lấy một lân cận ngẫu nhiên."""
    if len(tour) < 2:
        return tour[:]
    i, j = rng.sample(range(len(tour)), 2)
    return MOVES[move](tour, i, j)
