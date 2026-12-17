import random
import tkinter as tk
from tkinter import messagebox, filedialog

MOVES = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]

def neighbors(pos, n, visited):
    r, c = pos
    return [(r + dr, c + dc) for dr, dc in MOVES
            if 0 <= r + dr < n and 0 <= c + dc < n and (r + dr, c + dc) not in visited]


def attacks(a, b):
    return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]


def one_try(n, start, node_limit=400):
    """Satu percobaan: DFS berurutan Warnsdorff (+ sedikit acak), dibatasi node_limit."""
    path, visited, count = [start], {start}, [0]
    noise = random.choice([0.5, 1.5, 3.0])

    def dfs():
        if len(path) == n * n:
            return attacks(path[-1], path[0])
        count[0] += 1
        if count[0] > node_limit:
            return False
        options = neighbors(path[-1], n, visited)
        options.sort(key=lambda p: len(neighbors(p, n, visited)) + random.random() * noise)
        for p in options:
            path.append(p)
            visited.add(p)
            if dfs():
                return True
            path.pop()
            visited.discard(p)
        return False

    return list(path) if dfs() else None


def closed_tour(n, start, max_tries=5000):
    for tries in range(1, max_tries + 1):
        path = one_try(n, start)
        if path:
            return path, tries
    return None, max_tries


def to_alg(sq, n):
    return f"{chr(97 + sq[1])}{n - sq[0]}"


# ----------------------------------------------------------------------
#  BAGIAN GUI
# ----------------------------------------------------------------------
class KnightApp:
    LIGHT, DARK = "#fbd8b0", "#d08a3c"

    def __init__(self, root):
        self.root = root
        root.title("The Knight's Tour - Bagian B (Closed Tour)")

        self.n = tk.IntVar(value=8)
        self.speed = tk.IntVar(value=60)
        self.show_num = tk.BooleanVar(value=True)
        self.start, self.path, self.anim_job, self.cell = (0, 0), None, None, 60

        top = tk.Frame(root)
        top.pack(fill=tk.X, padx=8, pady=6)
        tk.Label(top, text="Ukuran papan:").grid(row=0, column=0)
        tk.Spinbox(top, from_=6, to=12, increment=2, width=4, state="readonly",
                   textvariable=self.n, command=self.on_size_change
                   ).grid(row=0, column=1, padx=4)
        tk.Label(top, text="Kecepatan:").grid(row=0, column=2, padx=(12, 0))
        tk.Scale(top, from_=1, to=100, orient=tk.HORIZONTAL, length=120,
                 variable=self.speed, showvalue=False).grid(row=0, column=3)
        tk.Checkbutton(top, text="Nomor langkah", variable=self.show_num,
                       command=self.redraw_full).grid(row=0, column=4, padx=10)

        btns = tk.Frame(root)
        btns.pack(fill=tk.X, padx=8)
        for text, cmd in [("Jalankan (animasi)", lambda: self.run(True)),
                          ("Tampilkan langsung", lambda: self.run(False)),
                          ("Reset", self.reset), ("Simpan rute", self.save)]:
            tk.Button(btns, text=text, command=cmd).pack(side=tk.LEFT, padx=2)

        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.canvas.pack(padx=8, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)
        self.status = tk.Label(root, anchor="w", justify="left")
        self.status.pack(fill=tk.X, padx=8, pady=(0, 8))
        self.on_size_change()

    # ---------- util ----------
    def center(self, sq):
        return sq[1] * self.cell + self.cell / 2, sq[0] * self.cell + self.cell / 2

    def stop_anim(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None

    # ---------- event ----------
    def on_size_change(self):
        self.stop_anim()
        n = self.n.get()
        self.cell = max(36, min(70, 640 // n))
        self.canvas.config(width=n * self.cell, height=n * self.cell)
        self.start, self.path = (0, 0), None
        self.draw_board()
        self.status.config(text="Klik sebuah kotak untuk memilih posisi awal kuda.")

    def on_click(self, e):
        n = self.n.get()
        r, c = int(e.y // self.cell), int(e.x // self.cell)
        if 0 <= r < n and 0 <= c < n:
            self.stop_anim()
            self.start, self.path = (r, c), None
            self.draw_board()
            self.status.config(text=f"Posisi awal: {to_alg(self.start, n)}. "
                                    "Tekan 'Jalankan' untuk mencari rute.")

    def reset(self):
        self.stop_anim()
        self.path = None
        self.draw_board()
        self.status.config(text="Reset. Klik kotak untuk memilih posisi awal.")

    # ---------- gambar ----------
    def draw_board(self):
        self.canvas.delete("all")
        n, s = self.n.get(), self.cell
        for r in range(n):
            for c in range(n):
                self.canvas.create_rectangle(
                    c * s, r * s, (c + 1) * s, (r + 1) * s, outline="#8a5a20",
                    fill=self.LIGHT if (r + c) % 2 == 0 else self.DARK)
        x, y = self.center(self.start)
        self.canvas.create_text(x, y, text="\u265E", font=("Arial", int(s * 0.7)),
                                fill="black", tags="knight")

    def draw_step(self, i):
        a, b = self.path[i - 1], self.path[i]
        (x1, y1), (x2, y2) = self.center(a), self.center(b)
        self.canvas.create_line(x1, y1, x2, y2, fill="#1b3a8a", width=2)
        if self.show_num.get():
            self.canvas.create_text(x2, y2, text=str(i + 1), fill="#600",
                                    font=("Arial", max(8, self.cell // 4), "bold"))
        self.canvas.delete("knight")
        self.canvas.create_text(x2, y2, text="\u265E", font=("Arial", int(self.cell * 0.5)),
                                fill="black", tags="knight")

    def draw_closing(self):
        (x1, y1), (x2, y2) = self.center(self.path[-1]), self.center(self.path[0])
        self.canvas.create_line(x1, y1, x2, y2, fill="#c0392b", width=3,
                                dash=(6, 4), arrow=tk.LAST)

    def mark_start(self):
        x, y = self.center(self.start)
        r = self.cell * 0.2
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#2a8a2a", outline="")
        if self.show_num.get():
            self.canvas.create_text(x, y, text="1", fill="white",
                                    font=("Arial", max(8, self.cell // 4), "bold"))

    def redraw_full(self):
        if not self.path:
            return
        self.stop_anim()
        self.draw_board()
        self.mark_start()
        for i in range(1, len(self.path)):
            self.draw_step(i)
        self.finish()

    # ---------- jalankan ----------
    def run(self, animate):
        self.stop_anim()
        n = self.n.get()
        self.status.config(text="Mencari rute...")
        self.root.update_idletasks()
        self.path, tries = closed_tour(n, self.start)
        if self.path is None:
            self.status.config(text="Rute tidak ditemukan.")
            messagebox.showinfo("Hasil", "Rute tidak ditemukan, coba jalankan lagi.")
            return
        self.tries = tries
        self.draw_board()
        self.mark_start()
        if animate:
            self.animate(1)
        else:
            for i in range(1, len(self.path)):
                self.draw_step(i)
            self.finish()

    def animate(self, i):
        if i >= len(self.path):
            self.anim_job = None
            self.finish()
            return
        self.draw_step(i)
        self.anim_job = self.root.after(max(5, 400 - self.speed.get() * 4),
                                        lambda: self.animate(i + 1))

    def finish(self):
        n = self.n.get()
        self.canvas.delete("knight")
        self.draw_closing()
        self.status.config(text=(
            f"Selesai: {len(self.path)} kotak dikunjungi (CLOSED tour, ditemukan setelah "
            f"{self.tries} percobaan).\nAwal: {to_alg(self.path[0], n)}   "
            f"Akhir: {to_alg(self.path[-1], n)}   -> kotak akhir menyerang kotak awal "
            "(garis putus-putus merah)"))

    def save(self):
        if not self.path:
            messagebox.showinfo("Simpan", "Belum ada rute. Jalankan program dulu.")
            return
        n = self.n.get()
        f = filedialog.asksaveasfilename(defaultextension=".txt",
                                         initialfile="rute_closed_tour.txt")
        if not f:
            return
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(f"Closed Knight's Tour papan {n}x{n}\n")
            for i, sq in enumerate(self.path, 1):
                fh.write(f"{i:3d}. {to_alg(sq, n)}\n")
            fh.write(f"Kembali ke {to_alg(self.path[0], n)} (siklus tertutup)\n")
        messagebox.showinfo("Simpan", "Rute berhasil disimpan.")


if __name__ == "__main__":
    root = tk.Tk()
    KnightApp(root)
    root.mainloop()
