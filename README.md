# TSP: Hill Climbing và Bat Algorithm

Yêu cầu Python 3.11 trở lên.

    pip install -r requirements.txt
    python -m unittest                    # chạy test
    python main.py                        # mở giao diện
    python -m src.benchmark.run --runs 10 # chạy thực nghiệm, kết quả ở results/

## Phân công file
| File | Người phụ trách |
| --- | --- |
| src/core/, main.py | Hiếu |
| src/algorithms/hill_climbing.py | Khang |
| src/algorithms/bat_algorithm.py | Hưng |
| src/gui/, src/benchmark/, data/ | Khôi |

## Interface (đổi phải báo cả nhóm)
- `TSPProblem.load(path)`: đọc `.json` (`{"name":..., "coords":[[x,y],...]}`) hoặc `.tsp` EUC_2D.
- `problem.n`, `distance(i,j)`, `cost(tour)`, `is_feasible(tour)`, `random_solution(rng)`.
- `solve(problem, *, seed=0, time_limit_s=60, on_progress=None, **params) -> Result`
- `on_progress(iteration, best_cost, best_tour)`
- `neighbors.py`: `swap`, `insert`, `two_opt`, `two_opt_delta`, `move_indices`, `random_neighbor`.

## Git
    git switch dev
    git switch -c feat/ten-viec
    git commit -m "[feat] mô tả ngắn"
    git push -u origin feat/ten-viec

Dữ liệu TSPLIB lấy từ https://github.com/mastqe/tsplib (ghi nguồn trong báo cáo).
