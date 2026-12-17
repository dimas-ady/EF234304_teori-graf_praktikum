import random

N = 8
START = "a8"

MOVES = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]


def to_alg(pos):
    return f"{chr(97 + pos[1])}{N - pos[0]}"


def from_alg(text):
    return N - int(text[1:]), ord(text[0].lower()) - 97


def neighbors(pos, visited):
    r, c = pos
    result = []
    for dr, dc in MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < N and 0 <= nc < N and (nr, nc) not in visited:
            result.append((nr, nc))
    return result


def attacks(a, b):
    return sorted((abs(a[0] - b[0]), abs(a[1] - b[1]))) == [1, 2]


def one_try(start):
    path = [start]
    visited = {start}
    while len(path) < N * N:
        options = neighbors(path[-1], visited)
        if not options:
            return None
        options.sort(key=lambda p: (len(neighbors(p, visited)), random.random()))
        path.append(options[0])
        visited.add(options[0])
    return path


def closed_tour(start):
    tries = 0
    while True:
        tries += 1
        path = one_try(start)
        if path and attacks(path[-1], path[0]):
            return path, tries


def show_text(path):
    board = [[0] * N for _ in range(N)]
    for i, (r, c) in enumerate(path):
        board[r][c] = i + 1
    for i, row in enumerate(board):
        print(f"{N - i:>2} | " + " ".join(f"{v:>2}" for v in row))
    print("     " + " ".join(f"{chr(97 + j):>2}" for j in range(N)))


def show_plot(path):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 7))
    for r in range(N):
        for c in range(N):
            ax.add_patch(plt.Rectangle((c, N - 1 - r), 1, 1,
                         color="#f0d9b5" if (r + c) % 2 == 0 else "#b58863"))
    pts = path + [path[0]]
    ax.plot([c + .5 for r, c in pts], [N - 1 - r + .5 for r, c in pts],
            color="#c0392b", linewidth=1.8)
    for i, (r, c) in enumerate(path):
        ax.text(c + .5, N - 1 - r + .5, i + 1, ha="center", va="center",
                fontsize=8, color="white",
                bbox=dict(boxstyle="circle,pad=0.15", fc="#2c3e50", ec="none"))
    ax.set_xlim(0, N); ax.set_ylim(0, N); ax.set_aspect("equal")
    ax.set_xticks([i + .5 for i in range(N)], [chr(97 + i) for i in range(N)])
    ax.set_yticks([i + .5 for i in range(N)], [str(i + 1) for i in range(N)])
    ax.tick_params(length=0)
    ax.set_title(f"Knight's Tour {N}x{N} - Closed Tour")
    fig.savefig("knights_tour.png", dpi=150, bbox_inches="tight")
    print("Gambar disimpan ke knights_tour.png")
    plt.show()


path, tries = closed_tour(from_alg(START))
print(f"Tour ditemukan setelah {tries} percobaan")
print(f"Awal: {to_alg(path[0])}   Akhir: {to_alg(path[-1])}")
print("Rute:", " -> ".join(to_alg(p) for p in path), "\n")
show_text(path)

try:
    show_plot(path)
except ImportError:
    print("\n(matplotlib uninstalled; install matplotlib to show the image)")
