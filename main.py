"""Chạy thử phần lõi: python main.py [file dữ liệu]."""
import random
import sys

from src.core.problem import TSPProblem


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "data/edge/square4.json"
    try:
        problem = TSPProblem.load(path)
    except (OSError, ValueError) as error:
        sys.exit(f"Lỗi đọc dữ liệu: {error}")
    tour = problem.random_solution(random.Random(0))
    print(f"{problem.name}: {problem.n} thành phố")
    print(f"Chu trình ngẫu nhiên: {tour}, độ dài = {problem.cost(tour):.2f}")


if __name__ == "__main__":
    main()
