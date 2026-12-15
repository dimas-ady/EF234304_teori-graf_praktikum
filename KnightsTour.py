"""
TUGAS PRAKTIKUM TEORI GRAF - THE KNIGHT'S TOUR
BAGIAN A : OPEN TOUR (kuda boleh mengakhiri perjalanan di kotak mana saja)

Model graf:
  - Simpul (vertex)  : setiap kotak papan catur (baris, kolom)
  - Sisi (edge)      : dua kotak dihubungkan jika bisa ditempuh dengan satu
                       langkah kuda (bentuk L)
  - Knight's Tour    : mencari JALUR HAMILTON pada graf tersebut
                       (mengunjungi setiap simpul tepat satu kali)

Algoritma:
  Backtracking (DFS) + heuristik Warnsdorff
  (selalu coba dulu kotak tujuan yang punya langkah lanjutan paling sedikit).

Fitur:
  - Ukuran papan bisa diubah (5 s.d. 12)
  - Posisi awal kuda dipilih dengan KLIK pada papan
  - Animasi perjalanan + kecepatan bisa diatur
  - Rute digambar berupa garis seperti pada gambar soal
  - Opsi tampil/sembunyikan nomor langkah
  - Informasi kotak akhir & apakah kebetulan juga berupa closed tour
  - Simpan rute ke file teks

Cara menjalankan:  python knights_tour_open.py
"""

import sys
import tkinter as tk
from tkinter import messagebox, filedialog

MOVES = [(2, 1), (1, 2), (-1, 2), (-2, 1),
         (-2, -1), (-1, -2), (1, -2), (2, -1)]


# ----------------------------------------------------------------------
#  BAGIAN ALGORITMA (tidak bergantung pada GUI, mudah dipakai Bagian B)
# ----------------------------------------------------------------------
def neighbors(r, c, n):
    """Semua kotak yang bisa dicapai kuda dari (r, c) pada papan n x n."""
    return [(r + dr, c + dc) for dr, dc in MOVES
            if 0 <= r + dr < n and 0 <= c + dc < n]


def can_attack(a, b):
    """True jika kuda di kotak a menyerang kotak b (terhubung satu sisi)."""
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return (dr, dc) in ((1, 2), (2, 1))


def solve_open_tour(n, start, node_limit=3_000_000):
    """
    Cari open tour dari kotak `start` (baris, kolom), indeks mulai 0.
    Mengembalikan list kotak berurutan (panjang n*n) atau None bila tidak
    ditemukan / tidak ada solusi.
    """
    total = n * n
    visited = [[False] * n for _ in range(n)]
    path = []
    counter = [0]
    sys.setrecursionlimit(10000)

    def degree(r, c):
        return sum(1 for nr, nc in neighbors(r, c, n) if not visited[nr][nc])

    def dfs(r, c):
        visited[r][c] = True
        path.append((r, c))
        if len(path) == total:
            return True
        counter[0] += 1
        if counter[0] > node_limit:
            path.pop()
            visited[r][c] = False
            return False

        # Warnsdorff: urutkan kandidat berdasarkan jumlah langkah lanjutan
        cand = [(degree(nr, nc), nr, nc)
                for nr, nc in neighbors(r, c, n) if not visited[nr][nc]]
        cand.sort()
        for _, nr, nc in cand:
            if dfs(nr, nc):
                return True
            if counter[0] > node_limit:
                break

        path.pop()
        visited[r][c] = False
        return False

    return list(path) if dfs(*start) else None


def to_notation(sq, n):
    """Ubah (baris, kolom) ke notasi catur, mis. (0,0) -> a1 (baris 0 = atas)."""
    r, c = sq
    return f"{chr(ord('a') + c)}{n - r}"


# ----------------------------------------------------------------------
#  BAGIAN GUI
# ----------------------------------------------------------------------
class KnightApp:
    LIGHT = "#fbd8b0"
    DARK = "#d08a3c"

    def __init__(self, root):
        self.root = root
        root.title("The Knight's Tour - Bagian A (Open Tour)")

        self.n = tk.IntVar(value=8)
        self.speed = tk.IntVar(value=60)
        self.show_num = tk.BooleanVar(value=True)
        self.start = (0, 0)
        self.path = None
        self.anim_job = None
        self.cell = 60

        # ---- panel kontrol ----
        top = tk.Frame(root)
        top.pack(side=tk.TOP, fill=tk.X, padx=8, pady=6)

        tk.Label(top, text="Ukuran papan:").grid(row=0, column=0, sticky="w")
        tk.Spinbox(top, from_=5, to=12, width=4, textvariable=self.n,
                   command=self.on_size_change).grid(row=0, column=1, padx=4)

        tk.Label(top, text="Kecepatan:").grid(row=0, column=2, padx=(12, 0))
        tk.Scale(top, from_=1, to=100, orient=tk.HORIZONTAL, length=120,
                 variable=self.speed, showvalue=False).grid(row=0, column=3)

        tk.Checkbutton(top, text="Nomor langkah", variable=self.show_num,
                       command=self.redraw_full).grid(row=0, column=4, padx=10)

        btns = tk.Frame(root)
        btns.pack(side=tk.TOP, fill=tk.X, padx=8)
        tk.Button(btns, text="Jalankan (animasi)",
                  command=lambda: self.run(animate=True)).pack(side=tk.LEFT, padx=2)
        tk.Button(btns, text="Tampilkan langsung",
                  command=lambda: self.run(animate=False)).pack(side=tk.LEFT, padx=2)
        tk.Button(btns, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=2)
        tk.Button(btns, text="Simpan rute", command=self.save).pack(side=tk.LEFT, padx=2)

        self.canvas = tk.Canvas(root, bg="white", highlightthickness=0)
        self.canvas.pack(padx=8, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)

        self.status = tk.Label(root, anchor="w", justify="left",
                               text="Klik sebuah kotak untuk memilih posisi awal kuda.")
        self.status.pack(fill=tk.X, padx=8, pady=(0, 8))

        self.on_size_change()

    # ---------- util ----------
    def size(self):
        try:
            return max(5, min(12, int(self.n.get())))
        except (ValueError, tk.TclError):
            return 8

    def center(self, sq):
        r, c = sq
        return (c * self.cell + self.cell / 2, r * self.cell + self.cell / 2)

    def stop_anim(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None

    # ---------- event ----------
    def on_size_change(self):
        self.stop_anim()
        n = self.size()
        self.cell = max(36, min(70, 640 // n))
        self.canvas.config(width=n * self.cell, height=n * self.cell)
        self.start = (0, 0)
        self.path = None
        self.draw_board()
        self.set_status("Klik sebuah kotak untuk memilih posisi awal kuda.")

    def on_click(self, e):
        n = self.size()
        c, r = int(e.x // self.cell), int(e.y // self.cell)
        if 0 <= r < n and 0 <= c < n:
            self.stop_anim()
            self.start = (r, c)
            self.path = None
            self.draw_board()
            self.set_status(f"Posisi awal: {to_notation(self.start, n)}. "
                            "Tekan 'Jalankan' untuk mencari rute.")

    def reset(self):
        self.stop_anim()
        self.path = None
        self.draw_board()
        self.set_status("Reset. Klik kotak untuk memilih posisi awal.")

    def set_status(self, text):
        self.status.config(text=text)

    # ---------- gambar ----------
    def draw_board(self):
        self.canvas.delete("all")
        n, s = self.size(), self.cell
        for r in range(n):
            for c in range(n):
                color = self.LIGHT if (r + c) % 2 == 0 else self.DARK
                self.canvas.create_rectangle(c * s, r * s, (c + 1) * s, (r + 1) * s,
                                             fill=color, outline="#8a5a20")
        x, y = self.center(self.start)
        self.canvas.create_text(x, y, text="\u265E", font=("Arial", int(s * 0.7)),
                                fill="black", tags="knight")

    def draw_step(self, i):
        """Gambar langkah ke-i (garis dari path[i-1] ke path[i])."""
        s = self.cell
        a, b = self.path[i - 1], self.path[i]
        x1, y1 = self.center(a)
        x2, y2 = self.center(b)
        self.canvas.create_line(x1, y1, x2, y2, fill="#1b3a8a", width=2,
                                arrow=tk.LAST if i == len(self.path) - 1 else None)
        if self.show_num.get():
            self.canvas.create_text(x2, y2, text=str(i + 1), fill="#600",
                                    font=("Arial", max(8, s // 4), "bold"))
        self.canvas.delete("knight")
        self.canvas.create_text(x2, y2 - (0 if self.show_num.get() else 0),
                                text="\u265E", font=("Arial", int(s * 0.5)),
                                fill="black", tags="knight")

    def redraw_full(self):
        if not self.path:
            return
        self.stop_anim()
        self.draw_board()
        self.mark_start()
        for i in range(1, len(self.path)):
            self.draw_step(i)
        self.finish_info()

    def mark_start(self):
        x, y = self.center(self.start)
        r = self.cell * 0.2
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#2a8a2a",
                                outline="", tags="startdot")
        if self.show_num.get():
            self.canvas.create_text(x, y, text="1", fill="white",
                                    font=("Arial", max(8, self.cell // 4), "bold"))

    # ---------- jalankan ----------
    def run(self, animate):
        self.stop_anim()
        n = self.size()
        if n % 2 == 1 and (self.start[0] + self.start[1]) % 2 == 1:
            messagebox.showwarning(
                "Tidak ada solusi",
                f"Pada papan {n}x{n} (ganjil), tour hanya mungkin dimulai dari "
                "kotak berwarna sama dengan kotak pojok. Pilih kotak lain.")
            return

        self.set_status("Mencari rute...")
        self.root.update_idletasks()
        self.path = solve_open_tour(n, self.start)
        if self.path is None:
            self.set_status("Rute tidak ditemukan dari kotak ini.")
            messagebox.showinfo("Hasil", "Rute tidak ditemukan dari posisi awal tersebut.")
            return

        self.draw_board()
        self.mark_start()
        if animate:
            self.animate(1)
        else:
            for i in range(1, len(self.path)):
                self.draw_step(i)
            self.finish_info()

    def animate(self, i):
        if i >= len(self.path):
            self.anim_job = None
            self.finish_info()
            return
        self.draw_step(i)
        delay = max(5, 400 - self.speed.get() * 4)
        self.anim_job = self.root.after(delay, lambda: self.animate(i + 1))

    def finish_info(self):
        n = self.size()
        end = self.path[-1]
        jenis = ("kebetulan juga CLOSED tour (kotak akhir menyerang kotak awal)"
                 if can_attack(end, self.path[0]) else "OPEN tour")
        self.set_status(f"Selesai: {len(self.path)} kotak dikunjungi.\n"
                        f"Awal: {to_notation(self.path[0], n)}   "
                        f"Akhir: {to_notation(end, n)}   -> {jenis}")

    def save(self):
        if not self.path:
            messagebox.showinfo("Simpan", "Belum ada rute. Jalankan program dulu.")
            return
        n = self.size()
        f = filedialog.asksaveasfilename(defaultextension=".txt",
                                         initialfile="rute_knights_tour.txt")
        if not f:
            return
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(f"Open Knight's Tour papan {n}x{n}\n")
            for i, sq in enumerate(self.path, 1):
                fh.write(f"{i:3d}. {to_notation(sq, n)}  (baris {sq[0]+1}, kolom {sq[1]+1})\n")
        messagebox.showinfo("Simpan", "Rute berhasil disimpan.")


if __name__ == "__main__":
    root = tk.Tk()
    KnightApp(root)
    root.mainloop()