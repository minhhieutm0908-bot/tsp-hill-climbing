"""Đọc dữ liệu JSON và TSPLIB (chỉ hỗ trợ EUC_2D)."""
import json
import math
from pathlib import Path


def read_instance(path):
    """Trả về (tên, danh sách toạ độ, có làm tròn khoảng cách không)."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return _parse_json(text, path.stem)
    if path.suffix.lower() == ".tsp":
        return _parse_tsplib(text, path.stem)
    raise ValueError(f"Không hỗ trợ định dạng: {path.suffix}")


def _to_point(values):
    """Chuyển một cặp giá trị thành toạ độ, báo lỗi nếu sai."""
    if len(values) != 2:
        raise ValueError(f"Toạ độ phải gồm x và y: {values}")
    x, y = float(values[0]), float(values[1])
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError(f"Toạ độ không hợp lệ: {values}")
    return x, y


def _parse_json(text, default_name):
    try:
        data = json.loads(text)
        coords = [_to_point(p) for p in data["coords"]]
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError(f"File JSON sai định dạng: {error}") from error
    return data.get("name", default_name), coords, False


def _parse_tsplib(text, default_name):
    header, coords, in_section = {}, [], False
    for line in (raw.strip() for raw in text.splitlines()):
        if not line or line == "EOF":
            continue
        if line == "NODE_COORD_SECTION":
            in_section = True
        elif in_section:
            coords.append(_to_point(line.split()[1:]))
        elif ":" in line:
            key, value = line.split(":", 1)
            header[key.strip()] = value.strip()
    if header.get("EDGE_WEIGHT_TYPE") != "EUC_2D":
        raise ValueError("Chỉ hỗ trợ EDGE_WEIGHT_TYPE: EUC_2D")
    if int(header.get("DIMENSION", -1)) != len(coords):
        raise ValueError("DIMENSION không khớp số thành phố")
    # TSPLIB quy định làm tròn từng cạnh về số nguyên gần nhất
    return header.get("NAME", default_name), coords, True
