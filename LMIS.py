"""Largest Increasing Subsequence visualizer."""

import re
import random
import tkinter as tk
from tkinter import filedialog, messagebox


SAMPLE_SEQUENCE = "4, 1, 13, 7, 0, 2, 8, 11, 3"
MAX_VALUES = 60
MAX_TREE_NODES = 1200


def parse_sequence(text):
    """Parse comma-, semicolon-, or whitespace-separated integers."""
    parts = [part for part in re.split(r"[\s,;]+", text.strip()) if part]
    if not parts:
        raise ValueError("Masukkan urutan bilangan terlebih dahulu.")
    if len(parts) > MAX_VALUES:
        raise ValueError(f"Visualisasi dibatasi hingga {MAX_VALUES} bilangan.")
    try:
        return [int(part) for part in parts]
    except ValueError as exc:
        raise ValueError("Semua nilai harus berupa bilangan bulat.") from exc


def _calculate_lmis(values):
    """Return the LIS, its indices, and the DP predecessor data."""
    if not values:
        return [], [], [], []

    lengths = [1] * len(values)
    previous = [-1] * len(values)
    for end in range(len(values)):
        for start in range(end):
            if values[start] < values[end] and lengths[start] + 1 > lengths[end]:
                lengths[end] = lengths[start] + 1
                previous[end] = start

    end = max(range(len(values)), key=lambda index: (lengths[index], -index))
    indices = []
    while end != -1:
        indices.append(end)
        end = previous[end]
    indices.reverse()
    return [values[index] for index in indices], indices, previous, lengths


def longest_increasing_subsequence(values):
    """Return one strictly increasing subsequence and its source indices."""
    subsequence, indices, _, _ = _calculate_lmis(values)
    return subsequence, indices


def count_subsequence_tree_nodes(values):
    """Count nodes in the complete tree of increasing subsequences."""
    suffix_counts = [1] * len(values)
    for index in range(len(values) - 1, -1, -1):
        suffix_counts[index] += sum(
            suffix_counts[next_index]
            for next_index in range(index + 1, len(values))
            if values[index] < values[next_index]
        )
    return 1 + sum(suffix_counts)


def build_subsequence_tree(values, preferred_indices, limit=MAX_TREE_NODES):
    """Build the increasing-subsequence tree, marking branches past the limit."""
    total_nodes = count_subsequence_tree_nodes(values)
    nodes = [{
        "index": None, "parent": -1, "children": [], "depth": 0,
        "kind": "root", "best_prefix": True,
    }]
    node_count = 1
    truncated = total_nodes > limit

    def candidates_for(parent_id):
        parent = nodes[parent_id]
        parent_index = parent["index"]
        if parent_index is None:
            options = list(range(len(values)))
        else:
            options = [
                index for index in range(parent_index + 1, len(values))
                if values[parent_index] < values[index]
            ]

        if truncated and parent["best_prefix"]:
            path_depth = parent["depth"]
            if path_depth < len(preferred_indices):
                preferred = preferred_indices[path_depth]
                options.sort(key=lambda index: index != preferred)
        return options

    pending = [(0, candidates_for(0), 0)]
    while pending:
        parent_id, candidates, position = pending.pop()
        if position >= len(candidates):
            continue

        parent = nodes[parent_id]
        if node_count >= limit:
            marker_id = len(nodes)
            nodes.append({
                "index": None, "parent": parent_id, "children": [],
                "depth": parent["depth"] + 1, "kind": "truncated",
                "best_prefix": False,
            })
            parent["children"].append(marker_id)
            continue

        index = candidates[position]
        pending.append((parent_id, candidates, position + 1))
        best_prefix = (
            parent["best_prefix"]
            and parent["depth"] < len(preferred_indices)
            and index == preferred_indices[parent["depth"]]
        )
        child_id = len(nodes)
        nodes.append({
            "index": index, "parent": parent_id, "children": [],
            "depth": parent["depth"] + 1, "kind": "value",
            "best_prefix": best_prefix,
        })
        parent["children"].append(child_id)
        node_count += 1
        pending.append((child_id, candidates_for(child_id), 0))

    return nodes, truncated, total_nodes


class LMISApp:
    BACKGROUND = "#fff4d6"
    INK = "#382c22"
    MUTED = "#756657"
    EDGE = "#c8b89d"
    ACCENT = "#a4472d"
    NODE = "#f4d7a4"

    def __init__(self, root):
        self.root = root
        root.title("Largest Increasing Subsequence")
        root.configure(bg=self.BACKGROUND)
        root.minsize(720, 560)

        self.sequence_text = tk.StringVar(value=SAMPLE_SEQUENCE)
        self.random_count = tk.IntVar(value=12)
        self.speed = tk.IntVar(value=55)
        self.show_indices = tk.BooleanVar(value=True)
        self.values = []
        self.subsequence = []
        self.indices = []
        self.predecessors = []
        self.lengths = []
        self.tree_nodes = []
        self.best_tree_path = []
        self.tree_truncated = False
        self.total_tree_nodes = 0
        self.animation_job = None
        self.cell_positions = []

        controls = tk.Frame(root, bg=self.BACKGROUND)
        controls.pack(fill=tk.X, padx=14, pady=(12, 6))
        tk.Label(
            controls, text="Urutan bilangan:", bg=self.BACKGROUND, fg=self.INK,
            font=("Arial", 10, "bold")
        ).grid(row=0, column=0, sticky="w")
        self.input = tk.Entry(
            controls, textvariable=self.sequence_text, width=48,
            font=("Arial", 11), relief=tk.SOLID, bd=1
        )
        self.input.grid(row=0, column=1, sticky="ew", padx=(8, 0), ipady=5)
        self.input.bind("<Return>", lambda _event: self.solve(animate=False))
        tk.Label(
            controls, text="Jumlah acak (nilai 0-99):",
            bg=self.BACKGROUND, fg=self.INK,
            font=("Arial", 10)
        ).grid(row=1, column=0, sticky="w", pady=(7, 0))
        tk.Spinbox(
            controls, from_=1, to=MAX_VALUES, width=5,
            textvariable=self.random_count, font=("Arial", 10),
            relief=tk.SOLID, bd=1
        ).grid(row=1, column=1, sticky="w", padx=(8, 0), pady=(7, 0))
        self._button(controls, "Acak & cari", self.randomize).grid(
            row=1, column=2, padx=(8, 0), pady=(7, 0)
        )
        controls.columnconfigure(1, weight=1)

        actions = tk.Frame(root, bg=self.BACKGROUND)
        actions.pack(fill=tk.X, padx=14, pady=(0, 8))
        self._button(actions, "Cari subsekuens", lambda: self.solve(animate=False)).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self._button(actions, "Tampilkan bertahap", lambda: self.solve(animate=True)).pack(
            side=tk.LEFT, padx=6
        )
        self._button(actions, "Reset", self.reset).pack(side=tk.LEFT, padx=6)
        self.save_button = self._button(actions, "Simpan hasil", self.save)
        self.save_button.pack(side=tk.LEFT, padx=6)
        self.save_button.config(state=tk.DISABLED)
        tk.Checkbutton(
            actions, text="Indeks", variable=self.show_indices,
            command=self.redraw, bg=self.BACKGROUND, fg=self.INK,
            activebackground=self.BACKGROUND, selectcolor=self.BACKGROUND,
            font=("Arial", 10)
        ).pack(side=tk.RIGHT, padx=6)
        tk.Label(actions, text="Kecepatan:", bg=self.BACKGROUND, fg=self.INK).pack(
            side=tk.RIGHT, padx=(8, 0)
        )
        tk.Scale(
            actions, from_=1, to=100, orient=tk.HORIZONTAL, length=115,
            variable=self.speed, showvalue=False, bg=self.BACKGROUND,
            highlightthickness=0, troughcolor="#e8d4af"
        ).pack(side=tk.RIGHT)

        graph_frame = tk.Frame(root, bg=self.BACKGROUND)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=(2, 8))
        self.canvas = tk.Canvas(
            graph_frame, bg="#fffaf0", highlightthickness=1,
            highlightbackground="#d6c4a4"
        )
        horizontal = tk.Scrollbar(graph_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        vertical = tk.Scrollbar(graph_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        graph_frame.rowconfigure(0, weight=1)
        graph_frame.columnconfigure(0, weight=1)

        self.status = tk.Label(
            root, anchor="w", justify="left", bg=self.BACKGROUND, fg=self.INK,
            font=("Arial", 10), padx=14, pady=8,
            text="Masukkan bilangan dipisahkan koma, spasi, atau titik koma."
        )
        self.status.pack(fill=tk.X)
        self.draw_empty()
        self.input.focus_set()

    def _button(self, parent, text, command):
        button = tk.Button(
            parent, text=text, command=command, bg="#ead6b2", fg=self.INK,
            activebackground="#d9bc8e", activeforeground=self.INK,
            disabledforeground="#8f8577",
            relief=tk.RAISED, bd=1, padx=10, pady=6,
            font=("Arial", 10), cursor="hand2"
        )
        button.bind("<Enter>", lambda _event: button.config(bg="#dfc393")
                    if button["state"] == tk.NORMAL else None)
        button.bind("<Leave>", lambda _event: button.config(bg="#ead6b2")
                    if button["state"] == tk.NORMAL else None)
        return button

    def stop_animation(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

    def solve(self, animate):
        self.stop_animation()
        try:
            values = parse_sequence(self.sequence_text.get())
        except ValueError as exc:
            self.values = []
            self.subsequence = []
            self.indices = []
            self.predecessors = []
            self.lengths = []
            self.tree_nodes = []
            self.best_tree_path = []
            self.tree_truncated = False
            self.total_tree_nodes = 0
            self.save_button.config(state=tk.DISABLED)
            self.save_button.config(cursor="arrow")
            self.draw_empty(str(exc))
            self.set_status(f"Input tidak valid: {exc}")
            return

        self.set_status("Menghitung subsekuens meningkat terpanjang...")
        self.root.update_idletasks()
        self.values = values
        (
            self.subsequence, self.indices,
            self.predecessors, self.lengths
        ) = _calculate_lmis(values)
        (
            self.tree_nodes, self.tree_truncated, self.total_tree_nodes
        ) = build_subsequence_tree(values, self.indices)
        self.best_tree_path = self.find_best_tree_path()
        self.save_button.config(state=tk.NORMAL)
        self.save_button.config(cursor="hand2")
        self.draw_tree(highlight_count=0 if animate else len(self.indices))
        if animate and len(self.indices) > 1:
            self.animate(1)
        else:
            self.finish()

    def randomize(self):
        try:
            count = int(self.random_count.get())
        except (ValueError, tk.TclError):
            self.set_status("Jumlah bilangan acak harus berupa bilangan bulat.")
            return
        if not 1 <= count <= MAX_VALUES:
            self.set_status(f"Jumlah bilangan acak harus antara 1 dan {MAX_VALUES}.")
            return
        self.sequence_text.set(", ".join(str(random.randint(0, 99)) for _ in range(count)))
        self.solve(animate=False)

    def set_status(self, text):
        self.status.config(text=text)

    def draw_empty(self, message=None):
        self.canvas.delete("all")
        self.canvas.configure(scrollregion=(0, 0, 760, 360))
        text = message or "Pohon subsekuens akan muncul di sini setelah dihitung."
        self.canvas.create_text(
            380, 180, text=text, fill=self.MUTED,
            font=("Arial", 12), width=620, justify=tk.CENTER
        )

    def find_best_tree_path(self):
        path = []
        parent_id = 0
        for index in self.indices:
            child_id = next(
                (child for child in self.tree_nodes[parent_id]["children"]
                 if self.tree_nodes[child]["index"] == index),
                None
            )
            if child_id is None:
                break
            path.append(child_id)
            parent_id = child_id
        return path

    def draw_tree(self, highlight_count):
        self.canvas.delete("all")
        if not self.tree_nodes:
            self.draw_empty()
            return

        leaf_gap = 48
        level_gap = 78
        top = 72
        leaf_count = [0]
        total_leaves = sum(not node["children"] for node in self.tree_nodes)
        content_width = 96 + max(0, total_leaves - 1) * leaf_gap
        width = max(760, content_width)
        horizontal_offset = (width - content_width) / 2
        positions = {}

        def place(node_id):
            node = self.tree_nodes[node_id]
            children = node["children"]
            if children:
                child_positions = [place(child) for child in children]
                if node_id == 0:
                    x = width / 2
                else:
                    x = (child_positions[0][0] + child_positions[-1][0]) / 2
            else:
                x = 48 + horizontal_offset + leaf_count[0] * leaf_gap
                leaf_count[0] += 1
            y = top + node["depth"] * level_gap
            positions[node_id] = (x, y)
            return x, y

        place(0)
        deepest = max(node["depth"] for node in self.tree_nodes)
        height = max(420, top + deepest * level_gap + 58)
        visible_path = self.best_tree_path[:highlight_count]
        selected = set(visible_path)
        best_edges = set()
        previous = 0
        for node_id in visible_path:
            best_edges.add((previous, node_id))
            previous = node_id

        for child_id, node in enumerate(self.tree_nodes):
            parent_id = node["parent"]
            if parent_id < 0:
                continue
            x1, y1 = positions[parent_id]
            x2, y2 = positions[child_id]
            highlighted = (parent_id, child_id) in best_edges
            self.canvas.create_line(
                x1, y1 + 15, x2, y2 - 16,
                fill=self.ACCENT if highlighted else self.EDGE,
                width=3 if highlighted else 1
            )

        radius = 16
        for node_id, node in enumerate(self.tree_nodes):
            x, y = positions[node_id]
            if node["kind"] == "root":
                self.canvas.create_oval(
                    x - 14, y - 14, x + 14, y + 14,
                    fill="#fffaf0", outline=self.INK, width=1
                )
                continue
            if node["kind"] == "truncated":
                self.canvas.create_text(
                    x, y, text="...", fill=self.MUTED,
                    font=("Arial", 10, "bold")
                )
                continue

            chosen = node_id in selected
            self.canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=self.ACCENT if chosen else self.NODE,
                outline=self.INK, width=1
            )
            self.canvas.create_text(
                x, y, text=str(self.values[node["index"]]),
                fill="#ffffff" if chosen else self.INK,
                font=("Arial", 9, "bold")
            )
            if self.show_indices.get():
                self.canvas.create_text(
                    x, y + radius + 10, text=f"i{node['index'] + 1}",
                    fill=self.MUTED, font=("Arial", 8)
                )

        caption = "Setiap cabang memilih angka berikutnya yang lebih besar."
        if self.tree_truncated:
            caption += (
                f" Pohon {self.total_tree_nodes} simpul dipangkas pada "
                f"{MAX_TREE_NODES}; "
                "jalur LIS tetap ditampilkan."
            )
        self.canvas.create_text(
            width / 2, 22, text=caption, fill=self.INK,
            font=("Arial", 10), width=width - 32, justify=tk.CENTER
        )
        self.canvas.configure(scrollregion=(0, 0, width, height))

    def animate(self, count):
        self.draw_tree(count)
        if count >= len(self.indices):
            self.animation_job = None
            self.finish()
            return
        self.set_status(
            f"Menyorot langkah {count} dari {len(self.indices)} pada subsekuens terbaik..."
        )
        delay = max(20, 420 - self.speed.get() * 4)
        self.animation_job = self.root.after(delay, lambda: self.animate(count + 1))

    def finish(self):
        self.set_status(
            f"Subsekuens meningkat terpanjang: {self.subsequence} "
            f"(panjang {len(self.subsequence)}). "
            f"Posisi input: {[index + 1 for index in self.indices]}."
        )

    def redraw(self):
        if self.values:
            self.draw_tree(len(self.indices))

    def reset(self):
        self.stop_animation()
        self.values = []
        self.subsequence = []
        self.indices = []
        self.predecessors = []
        self.lengths = []
        self.tree_nodes = []
        self.best_tree_path = []
        self.tree_truncated = False
        self.total_tree_nodes = 0
        self.save_button.config(state=tk.DISABLED)
        self.save_button.config(cursor="arrow")
        self.draw_empty()
        self.set_status("Hasil direset. Masukkan urutan bilangan untuk memulai.")

    def save(self):
        if not self.subsequence:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="hasil_lmis.txt",
            filetypes=[("Teks", "*.txt"), ("Semua file", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as output:
                output.write("Largest Increasing Subsequence\n")
                output.write(f"Urutan input: {self.values}\n")
                output.write(f"Subsekuens: {self.subsequence}\n")
                output.write(f"Panjang: {len(self.subsequence)}\n")
                output.write(
                    f"Posisi input (mulai dari 1): "
                    f"{[index + 1 for index in self.indices]}\n"
                )
        except OSError as exc:
            messagebox.showerror("Gagal menyimpan", str(exc))
            return
        self.set_status(f"Hasil disimpan ke {path}")


if __name__ == "__main__":
    root = tk.Tk()
    LMISApp(root)
    root.mainloop()
