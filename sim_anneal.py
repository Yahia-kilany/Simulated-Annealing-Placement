import random
import math
import time
from master_tile import get_tile_type

class State:
    def __init__(self, placement=None, num_cells=100, num_nets=50,
                 nets={}, rows=10, cols=10):
        # nets : {net_id: [cell_ids]}
        self.nets = nets

        # placement : {cell_id: (x, y)}
        self.placement = placement

        self.num_cells = num_cells
        self.num_nets = num_nets
        self.rows = rows
        self.cols = cols

        # Reverse map: {(x, y): cell_id}
        self.pos_to_cell = {pos: cell for cell, pos in placement.items()}

        # cell to net : {cell: set(net_ids)}
        self.cell_to_nets = {c: set() for c in placement}
        for net_id, members in nets.items():
            for c in members:
                self.cell_to_nets[c].add(net_id)

        # placement cells not on the perimeter
        self.interior_cells = [
            c for c, (x, y) in placement.items()
            if 1 <= x <= cols - 2 and 1 <= y <= rows - 2
        ]

        # Tile buckets: {tile_type: [(x, y), ...]}
        self.tile_buckets = {}
        for x in range(1, cols - 1):
            for y in range(1, rows - 1):
                t = get_tile_type(x, y)
                self.tile_buckets.setdefault(t, []).append((x, y))
        self.net_box = {}
        for net_id, members in nets.items():
            xs = [placement[c][0] for c in members]
            ys = [placement[c][1] for c in members]
            self.net_box[net_id] = (min(xs), max(xs), min(ys), max(ys))

        # Total HPWL (kept up to date)
        self._hpwl = sum(
            (bb[1] - bb[0]) + (bb[3] - bb[2])
            for bb in self.net_box.values()
        )

    def _update_hpwl(self, moved_cells):
        """Recompute bounding boxes only for nets that contain a moved cell."""
        dirty_nets = set()
        for c in moved_cells:
            dirty_nets |= self.cell_to_nets[c]

        for net_id in dirty_nets:
            old_bb = self.net_box[net_id]
            self._hpwl -= (old_bb[1] - old_bb[0]) + (old_bb[3] - old_bb[2])
            members = self.nets[net_id]
            xs = [self.placement[c][0] for c in members]
            ys = [self.placement[c][1] for c in members]
            new_bb = (min(xs), max(xs), min(ys), max(ys))
            self.net_box[net_id] = new_bb
            self._hpwl += (new_bb[1] - new_bb[0]) + (new_bb[3] - new_bb[2])

    def HPWL(self):
        return self._hpwl
    def next(self):
        s = State.__new__(State)
        s.nets = self.nets
        s.num_cells = self.num_cells
        s.num_nets = self.num_nets
        s.rows = self.rows
        s.cols = self.cols
        s.cell_to_nets = self.cell_to_nets
        s.tile_buckets = self.tile_buckets
        s.interior_cells = self.interior_cells
        s.placement = self.placement.copy() 
        s.pos_to_cell = self.pos_to_cell.copy()
        s.net_box = self.net_box.copy()
        s._hpwl = self._hpwl
        # Randomly select a non-pin cell to move
        c1 = random.choice(s.interior_cells)
        x1, y1 = s.placement[c1]
        t = get_tile_type(x1, y1)

        # Get all positions of the same tile type
        candidates = s.tile_buckets.get(t, [])
        if not candidates:
            return s
        new_pos = random.choice(candidates)
        if new_pos == (x1, y1):
            return s
        if new_pos not in s.pos_to_cell:
            # Move if empty
            s.pos_to_cell.pop((x1, y1))
            s.placement[c1] = new_pos
            s.pos_to_cell[new_pos] = c1
            s._update_hpwl([c1])
        else:
            # Swap if occupied
            c2 = s.pos_to_cell[new_pos]
            s.placement[c1] = new_pos
            s.placement[c2] = (x1, y1)
            s.pos_to_cell[new_pos] = c1
            s.pos_to_cell[(x1, y1)] = c2
            s._update_hpwl([c1, c2])

        return s


def acceptance_probability(current, nxt, T):
    if nxt < current:
        return True
    return random.random() < math.exp(-(nxt - current) / T)


def sim_anneal(initial_state=None, cooling_rate=0.995):
    random.seed(time.time())
    if initial_state is None:
        raise ValueError("Initial state must be provided.")

    s = initial_state
    best = s
    current_HPWL = s.HPWL()
    best_HPWL = current_HPWL
    T = 500 * current_HPWL
    final_temp = 5e-5 * (current_HPWL / s.num_nets)
    print(f"Initial T: {T:.2f}  Final T: {final_temp:.6f}")

    iterations = 0
    while T > final_temp:
        iterations += 1
        for _ in range(20 * s.num_cells):
            s_next = s.next()
            next_HPWL = s_next.HPWL()
            if acceptance_probability(current_HPWL, next_HPWL, T):
                s = s_next
                current_HPWL = next_HPWL
                if next_HPWL < best_HPWL:
                    best = s
                    best_HPWL = next_HPWL
        T *= cooling_rate

    print(f"Iterations: {iterations}")
    return best_HPWL, best