from master_tile import get_tile_type
from sim_anneal import State, sim_anneal
from Parser import parse_file

COOLING_RATES = [0.85, 0.90, 0.95, 0.98]

def print_grid(state: State):
    pos_to_cell = state.placement.values()
    rows = state.rows
    cols = state.cols
    for y in range(rows):
        row = []
        for x in range(cols):
            is_perimeter = (x == 0 or x == cols - 1 or y == 0 or y == rows - 1)
            if (x, y) in pos_to_cell:
                row.append("P" if is_perimeter else str(get_tile_type(x, y)))
            else:
                row.append(".")
        print(" ".join(row))


def main():
    filename = "design_1_small.txt"  # change as needed
    initial_state = parse_file(filename)
    initial_hpwl = initial_state.HPWL()
    for cr in COOLING_RATES:
        print(f"\n{'='*60}")
        print(f"  CR = {cr}")
        print(f"{'='*60}\n")

        best_hpwl, best_state = sim_anneal(initial_state, cooling_rate=cr)
        print(f"  Initial HPWL: {initial_hpwl}")
        print(f"  Best HPWL: {best_hpwl}\n")
        print_grid(best_state)


if __name__ == "__main__":
    main()
