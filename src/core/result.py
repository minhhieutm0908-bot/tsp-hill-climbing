"""Kết quả trả về chung cho mọi thuật toán."""
from dataclasses import dataclass, field


@dataclass
class Result:
    solution: list              # hoán vị chỉ số thành phố
    cost: float                 # độ dài chu trình, càng nhỏ càng tốt
    feasible: bool              # có phải chu trình hợp lệ không
    runtime_s: float
    evaluations: int            # số lần đánh giá lời giải (kể cả tính delta)
    history: list = field(default_factory=list)  # cost tốt nhất theo vòng lặp
