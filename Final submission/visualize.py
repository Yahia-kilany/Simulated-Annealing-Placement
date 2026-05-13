import matplotlib.pyplot as plt

def load_cells(fname):
    cells = []

    with open(fname) as f:
        for line in f:
            parts = line.split()

            x = int(parts[1])
            y = int(parts[2])
            t = parts[3]

            cells.append((x, y, t))

    return cells


def draw(ax, cells, title):

    for x, y, t in cells:

        if t == "P":
            color = "black"
        elif t == "T0":
            color = "#4e79a7"
        elif t == "T1":
            color = "#59a14f"
        elif t == "T2":
            color = "#f28e2b"
        elif t == "T3":
            color = "#e15759"

        ax.scatter(x, y,
                   c=color,
                   s=120,
                   marker='s')

    ax.set_xlim(-1, 52)
    ax.set_ylim(52, -1)

    ax.grid(True)

    ax.set_title(title)


initial_cells = load_cells("placement_initial.txt")
final_cells = load_cells("placement_final.txt")

with open("stats.txt") as f:
    lines = f.readlines()

design_name = lines[0].strip()
cooling_rate = float(lines[1])
mode = lines[2].strip()

initial_hpwl = int(lines[3])
final_hpwl = int(lines[4])

runtime = float(lines[5])

fig, axs = plt.subplots(1, 2, figsize=(16, 8))

draw(
    axs[0],
    initial_cells,
    f"Initial Placement\nHPWL={initial_hpwl}"
)

draw(
    axs[1],
    final_cells,
    f"Final Placement\nHPWL={final_hpwl}"
)

fig.suptitle(
    f"{design_name} | Mode={mode} | CR={cooling_rate} | Runtime={runtime:.2f}s",
    fontsize=18
)

plt.tight_layout()

plt.show()