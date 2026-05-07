import argparse
from master_tile import get_tile_type
from sim_anneal import State, sim_anneal
from Parser import parse_file

COOLING_RATES = [0.85, 0.90, 0.95, 0.98]

def print_grid(placement: dict):
    pos_to_cell = {v: k for k, v in placement.items()}
    rows = max(pos_to_cell.keys(), key=lambda x: x[1])[1] + 1
    cols = max(pos_to_cell.keys(), key=lambda x: x[0])[0] + 1
    for y in range(rows):
        row = []
        for x in range(cols):
            is_perimeter = (x == 0 or x == cols - 1 or y == 0 or y == rows - 1)
            if (x, y) in pos_to_cell:
                if is_perimeter:
                    row.append("P")
                else:
                    row.append(str(get_tile_type(x, y)))
            else:
                row.append(".")
        print(" ".join(row))


def main():
    parser = argparse.ArgumentParser(
        description="Structured ASIC Simulated Annealing Placer"
    )
    parser.add_argument(
        "netlist",
        help="Path to the input netlist file (e.g. design_1_small.txt)"
    )
    parser.add_argument(
        "--cr",
        type=float,
        default=None,
        help="Cooling rate to use (0.85, 0.90, 0.95, 0.98). "
             "If omitted, all four rates are run."
    )
    args = parser.parse_args()

    if args.cr is not None and args.cr not in COOLING_RATES:
        parser.error(f"--cr must be one of {COOLING_RATES}, got {args.cr}")

    rates_to_run = [args.cr] if args.cr is not None else COOLING_RATES

    initial_state = parse_file(args.netlist)
    initial_hpwl = initial_state.HPWL()
    print(f"Loaded: {args.netlist}")
    print(f"Initial HPWL: {initial_hpwl}")

    for cr in rates_to_run:
        print(f"\n{'='*60}")
        print(f"  CR = {cr}")
        print(f"{'='*60}\n")

        best_hpwl, best_placement = sim_anneal(initial_state, cooling_rate=cr)
        print(f"  Initial HPWL : {initial_hpwl}")
        print(f"  Best HPWL    : {best_hpwl}\n")
        print_grid(best_placement)


if __name__ == "__main__":
    main()