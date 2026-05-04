import random
from master_tile import get_tile_type
from sim_anneal import State


def parse_file(filename):
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    # ---------- HEADER ----------
    num_cells, num_nets, rows, cols, num_pins = map(int, lines[0].split())

    placement = {}
    cell_types = {}

    idx = 1

    # ---------- COMPONENTS ----------
    for _ in range(num_cells):
        tokens = lines[idx].split()
        idx += 1

        comp_id = int(tokens[0])

        # PIN
        if tokens[-1] == "P":
            x = int(tokens[1])
            y = int(tokens[2])
            placement[comp_id] = (x, y)
            cell_types[comp_id] = "P"

        # CELL
        else:
            # convert T0 → "0" to match get_tile_type
            cell_types[comp_id] = tokens[1][1]

    # ---------- NETS ----------
    nets = {}
    for i in range(num_nets):
        tokens = list(map(int, lines[idx].split()))
        idx += 1

        count = tokens[0]
        nets[f"net{i+1}"] = tokens[1:1+count]

    # ---------- INITIAL PLACEMENT ----------
    occupied = set(placement.values())

    for comp_id, ctype in cell_types.items():
        if ctype == "P":
            continue

        while True:
            x = random.randint(1, cols - 2)
            y = random.randint(1, rows - 2)

            if (x, y) in occupied:
                continue

            if get_tile_type(x, y) == ctype:
                placement[comp_id] = (x, y)
                occupied.add((x, y))
                break

    # ---------- RETURN STATE ----------
    return State(
        placement=placement,
        nets=nets,
        num_cells=num_cells,
        num_nets=num_nets,
        rows=rows,
        cols=cols
    )