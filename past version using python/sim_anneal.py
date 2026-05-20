import random
import math
import time
from collections import namedtuple
from master_tile import get_tile_type

MoveProposal = namedtuple('MoveProposal', ['kind', 'c1', 'c2', 'old1', 'old2', 'new1', 'new2'])

class State:
    def __init__(self, placement=None, num_cells=100, num_nets=50,
                 nets={}, rows=10, cols=10):
        self.nets = nets
        self.placement = placement
        self.num_cells = num_cells
        self.num_nets = num_nets
        self.rows = rows
        self.cols = cols

        self.pos_to_cell = {pos: cell for cell, pos in placement.items()}

        self.cell_to_nets = {c: [] for c in placement}
        for net_id, members in nets.items():
            for c in members:
                self.cell_to_nets[c].append(net_id)

        self.interior_cells = [
            c for c, (x, y) in placement.items()
            if 1 <= x <= cols - 2 and 1 <= y <= rows - 2
        ]

        self.tile_buckets = {}
        for x in range(1, cols - 1):
            for y in range(1, rows - 1):
                t = get_tile_type(x, y)
                self.tile_buckets.setdefault(t, []).append((x, y))

        self.net_box = {}
        for net_id, members in nets.items():
            xmin = xmax = ymin = ymax = None
            for c in members:
                x, y = placement[c]
                if xmin is None:
                    xmin = xmax = x
                    ymin = ymax = y
                else:
                    if x < xmin: xmin = x
                    if x > xmax: xmax = x
                    if y < ymin: ymin = y
                    if y > ymax: ymax = y
            self.net_box[net_id] = (xmin, xmax, ymin, ymax)

        self._hpwl = sum(
            (bb[1] - bb[0]) + (bb[3] - bb[2])
            for bb in self.net_box.values()
        )

    def HPWL(self):
        return self._hpwl

    def _propose_move(self):
        # Propose a move selecting an interior cell and moving it to a random valid position.
        interior = self.interior_cells
        c1 = interior[int(random.random() * len(interior))]
        old1 = self.placement[c1]
        t = get_tile_type(old1[0], old1[1])

        candidates = self.tile_buckets.get(t)
        if not candidates:
            return None

        new1 = candidates[int(random.random() * len(candidates))]
        if new1 == old1:
            return None

        c2 = self.pos_to_cell.get(new1)
        if c2 is None:
            return MoveProposal(0, c1, None, old1, None, new1, None)
        else:
            return MoveProposal(1, c1, c2, old1, self.placement[c2], new1, old1)

    def delta_hpwl(self, prop):
        # Calculate the change in HPWL of the proposed move
        placement = self.placement
        net_box   = self.net_box
        c1, new1  = prop.c1, prop.new1

        if prop.kind == 0:  # move
            dirty = dict.fromkeys(self.cell_to_nets[c1])

            c2 = new2 = None
            ox1, oy1 = prop.old1
            nx1, ny1 = new1
        else:               # swap
            c2, new2  = prop.c2, prop.new2
            dirty = dict.fromkeys(self.cell_to_nets[c1] + self.cell_to_nets[c2])
            ox1, oy1 = prop.old1
            nx1, ny1 = new1
            ox2, oy2 = prop.old2
            nx2, ny2 = new2

        delta     = 0.0
        new_boxes = {}

        for net_id in dirty:
            bb = net_box[net_id]
            delta -= (bb[1] - bb[0]) + (bb[3] - bb[2])

            xmin = xmax = ymin = ymax = None
            for c in self.nets[net_id]:
                if c == c1:
                    x, y = nx1, ny1
                elif c == c2:
                    x, y = nx2, ny2
                else:
                    x, y = placement[c]

                if xmin is None:
                    xmin = xmax = x
                    ymin = ymax = y
                else:
                    if x < xmin: xmin = x
                    if x > xmax: xmax = x
                    if y < ymin: ymin = y
                    if y > ymax: ymax = y

            new_boxes[net_id] = (xmin, xmax, ymin, ymax)
            delta += (xmax - xmin) + (ymax - ymin)

        return delta, new_boxes

    def apply_move(self, prop, new_boxes, delta):
        # Update the state to the proposed move
        placement   = self.placement
        pos_to_cell = self.pos_to_cell
        net_box     = self.net_box

        #update placement for c1
        placement[prop.c1]   = prop.new1
        pos_to_cell[prop.new1] = prop.c1
        del pos_to_cell[prop.old1]

        #update placement for c2 if swap
        if prop.kind == 1: 
            placement[prop.c2]   = prop.new2
            pos_to_cell[prop.new2] = prop.c2

        # Update HPWL
        hpwl = self._hpwl
        for net_id, new_bb in new_boxes.items():
            old_bb = net_box[net_id]
            hpwl -= (old_bb[1] - old_bb[0]) + (old_bb[3] - old_bb[2])
            hpwl += (new_bb[1] - new_bb[0]) + (new_bb[3] - new_bb[2])
            net_box[net_id] = new_bb
        self._hpwl = hpwl

def sim_anneal(initial_state=None, cooling_rate=0.995):
    random.seed(time.time())
    if initial_state is None:
        raise ValueError("Initial state must be provided.")

    s = initial_state
    current_hpwl = s.HPWL()
    best_hpwl    = current_hpwl
    best_placement = s.placement.copy()

    T       = 500.0 * current_hpwl
    T_final = 5e-5 * current_hpwl / s.num_nets
    print(f"Initial T: {T:.2f}  Final T: {T_final:.6f}")

    _random = random.random
    _exp    = math.exp

    iterations  = 0
    moves_per_T = 20 * s.num_cells

    while T > T_final:
        for _ in range(moves_per_T):
            prop = s._propose_move()
            if prop is None:
                continue

            d, new_boxes = s.delta_hpwl(prop)

            if d < 0 or _random() < _exp(-d / T):
                s.apply_move(prop, new_boxes, d)
                current_hpwl += d
                if current_hpwl < best_hpwl:
                    best_hpwl = current_hpwl
                    best_placement = s.placement.copy()

        T *= cooling_rate
        iterations += 1
        print(f"Iter {iterations:4d}  T: {T:.4f}  "
              f"Current HPWL: {current_hpwl:.1f}  Best HPWL: {best_hpwl:.1f}")

    print(f"Iterations: {iterations}")
    return best_hpwl, best_placement