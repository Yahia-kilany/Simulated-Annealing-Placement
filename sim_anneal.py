import random
import math
import time
from master_tile import get_tile_type

class State:
    def __init__(self, placement=None, num_cells=100, num_nets=50, nets=[],rows=10, cols=10):
        self.nets = nets
        self.placement = placement
        self.num_cells = num_cells
        self.num_nets = num_nets
        self.rows = rows
        self.cols = cols

    def next(self):
        s_next = State.__new__(State)

        # copy state
        s_next.nets = self.nets
        s_next.num_cells = self.num_cells
        s_next.num_nets = self.num_nets
        s_next.rows = self.rows
        s_next.cols = self.cols
        s_next.placement = self.placement.copy()

        # pick random cell
        interior_cells = [
            c for c, (x, y) in s_next.placement.items()
            if not (x == 0 or x == self.cols - 1 or y == 0 or y == self.rows - 1)
        ]
        c1 = random.choice(interior_cells)
        x1, y1 = s_next.placement[c1]
        t = get_tile_type(x1, y1)
        # build reverse map (position → cell)
        pos_to_cell = {pos: cell for cell, pos in s_next.placement.items()}

        # find ALL sites of same tile type (occupied + empty)
        candidates = []
        for x in range(1, self.cols - 1):
            for y in range(1, self.rows -1):
                if (x, y) != (x1, y1) and get_tile_type(x, y) == t:
                    candidates.append((x, y))
        if not candidates:
            return s_next

        # pick random target site
        new_pos = random.choice(candidates)
        # --- CASE 1: empty → move ---
        if new_pos not in pos_to_cell:
            s_next.placement[c1] = new_pos

        # --- CASE 2: occupied → swap ---
        else:
            c2 = pos_to_cell[new_pos]

            # swap positions
            s_next.placement[c1], s_next.placement[c2] = (
                s_next.placement[c2],
                s_next.placement[c1],
            )

        return s_next
    
    def HPWL(self):
        total = 0
        for net in self.nets.values():
            xs = [self.placement[c][0] for c in net]
            ys = [self.placement[c][1] for c in net]
            total += (max(xs) - min(xs)) + (max(ys) - min(ys))
        return total


def acceptance_probability(HPWL, HPWL_next, T):
    if HPWL_next < HPWL:
        return True
    else:
        prob = math.exp(-(HPWL_next - HPWL) / T)
        return random.random() < prob


def sim_anneal(initial_state=None, cooling_rate=0.995):
    random.seed(time.time())

    if initial_state is None:
        raise ValueError("Initial state must be provided.")
    s = initial_state
    best = s
    current_HPWL = s.HPWL()
    best_HPWL = current_HPWL    
    T = 500*current_HPWL
    cr = cooling_rate  
    final_temp=5e-5 * (current_HPWL/s.num_cells)

    while T > final_temp:
        s_next = s.next()
        next_HPWL = s_next.HPWL()
        if acceptance_probability(current_HPWL, next_HPWL, T):
            s = s_next
            current_HPWL = next_HPWL
            if next_HPWL < best_HPWL:
                best = s
                best_HPWL = next_HPWL
        T *= cr

    return best_HPWL, best


# Run example
if __name__ == "__main__":
    best_hpwl, best_state = sim_anneal()
    print("Best HPWL:", best_hpwl)
    print("Best state:", best_state.placement)