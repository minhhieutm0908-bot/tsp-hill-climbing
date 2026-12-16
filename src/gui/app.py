"""Giao diện Tkinter (người phụ trách: Khôi): chạy và so sánh hai thuật toán."""
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ..algorithms import bat_algorithm, hill_climbing
from ..core.neighbors import MOVES
from ..core.problem import TSPProblem

SIZE = 440
NAMES = ("Hill Climbing", "Bat Algorithm")


class App:
    def __init__(self, root):
        self.root, self.problem, self.busy = root, None, False
        root.title("TSP: Hill Climbing và Bat Algorithm")
        bar = ttk.Frame(root, padding=6)
        bar.pack(fill="x")
        ttk.Button(bar, text="Mở file", command=self.open_file).pack(side="left")
        self.variant = self._combo(bar, "Biến thể", hill_climbing.VARIANTS)
        self.move = self._combo(bar, "Toán tử", ("two_opt", "swap", "insert"))
        self.fields = {}
        for key, label, value in (("restarts", "Restart", 5), ("n_bats", "Số dơi", 20),
                                  ("iterations", "Vòng lặp", 1000), ("seed", "Seed", 0),
                                  ("time_limit_s", "Giới hạn (s)", 60)):
            ttk.Label(bar, text=label).pack(side="left", padx=(8, 2))
            self.fields[key] = tk.StringVar(value=str(value))
            ttk.Entry(bar, textvariable=self.fields[key], width=6).pack(side="left")
        ttk.Button(bar, text="Chạy", command=self.run).pack(side="left", padx=8)
        self.status = ttk.Label(root, text="Hãy mở một file trong thư mục data/", padding=6)
        self.status.pack(fill="x")
        board = ttk.Frame(root)
        board.pack()
        self.canvases, self.labels = [], []
        for column, name in enumerate(NAMES):
            ttk.Label(board, text=name).grid(row=0, column=column)
            canvas = tk.Canvas(board, width=SIZE, height=SIZE, bg="white")
            canvas.grid(row=1, column=column, padx=4)
            label = ttk.Label(board, text="", justify="center")
            label.grid(row=2, column=column, pady=4)
            self.canvases.append(canvas)
            self.labels.append(label)

    def _combo(self, bar, label, values):
        ttk.Label(bar, text=label).pack(side="left", padx=(8, 2))
        box = ttk.Combobox(bar, values=list(values), state="readonly", width=10)
        box.current(0)
        box.pack(side="left")
        return box

    def open_file(self):
        if self.busy:
            return
        path = filedialog.askopenfilename(filetypes=[("Dữ liệu TSP", "*.json *.tsp")])
        if not path:
            return
        try:
            self.problem = TSPProblem.load(path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Lỗi dữ liệu", str(error))
            return
        self.status.config(text=f"{self.problem.name}: {self.problem.n} thành phố")
        for canvas, label in zip(self.canvases, self.labels):
            label.config(text="")
            self.draw(canvas, list(range(self.problem.n)), lines=False)

    def draw(self, canvas, tour, lines=True):
        canvas.delete("all")
        points = self.problem.coords
        if not points:
            return
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        scale = (SIZE - 30) / (max(max(xs) - min(xs), max(ys) - min(ys)) or 1)
        screen = [(15 + (x - min(xs)) * scale, SIZE - 15 - (y - min(ys)) * scale)
                  for x, y in points]
        if lines and len(tour) > 1:
            for k in range(len(tour)):
                canvas.create_line(*screen[tour[k - 1]], *screen[tour[k]], fill="#2563eb")
        for x, y in screen:
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#dc2626", outline="")

    def run(self):
        if self.busy or self.problem is None:
            return
        try:
            v = {key: int(var.get()) for key, var in self.fields.items()}
        except ValueError:
            messagebox.showerror("Lỗi", "Tham số phải là số nguyên")
            return
        common = {"seed": v["seed"], "time_limit_s": v["time_limit_s"]}
        jobs = ((hill_climbing, dict(common, variant=self.variant.get(),
                                     move=self.move.get(), restarts=v["restarts"])),
                (bat_algorithm, dict(common, n_bats=v["n_bats"],
                                     iterations=v["iterations"])))
        self.busy, self.output = True, []
        self.status.config(text="Đang chạy...")
        # Chạy ở luồng phụ để cửa sổ không bị đơ
        self.worker = threading.Thread(target=self._work, args=(self.problem, jobs), daemon=True)
        self.worker.start()
        self.root.after(100, self._poll)

    def _work(self, problem, jobs):
        try:
            for module, params in jobs:
                frames = []
                result = module.solve(problem, on_progress=lambda _i, _c, t: frames.append(t),
                                      **params)
                self.output.append((result, frames))
        except Exception as error:  # báo lỗi lên giao diện
            self.output.append(error)

    def _poll(self):
        if self.worker.is_alive():
            self.root.after(100, self._poll)
            return
        if self.output and isinstance(self.output[-1], Exception):
            self.busy = False
            self.status.config(text="Lỗi")
            messagebox.showerror("Lỗi", str(self.output[-1]))
            return
        for (result, _), label in zip(self.output, self.labels):
            label.config(text=f"Độ dài: {result.cost:.2f}\nThời gian: {result.runtime_s:.3f}s\n"
                              f"Số lần đánh giá: {result.evaluations}")
        self._animate(0)

    def _animate(self, step, total=80):
        # Phát lại tối đa 80 khung hình nên không ảnh hưởng thời gian đo
        for (result, frames), canvas in zip(self.output, self.canvases):
            index = min(len(frames) - 1, step * len(frames) // total)
            self.draw(canvas, frames[index] if step < total else result.solution)
        if step < total:
            self.root.after(30, self._animate, step + 1)
        else:
            self.busy = False
            self.status.config(text=f"{self.problem.name}: chạy xong")


def run_app():
    root = tk.Tk()
    App(root)
    root.mainloop()
