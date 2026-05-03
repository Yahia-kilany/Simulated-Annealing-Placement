import random
import math
import time

class State:
    def __init__(self, placement=None, num_cells=100, num_nets=50, nets=[]):
        self.nets = nets
        self.placement = placement
        self.num_cells = num_cells
        self.num_nets = num_nets

    def next(self):
        # Create a neighboring state
        s_next = State.__new__(State)
        moves = 20 * self.num_cells
        while moves > 0:
            moves -= 1
        # TODO: Modify s_next.placement to create a neighbor (swap two cells)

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

    s = State(data=initial_state)
    best = s
    current_HPWL = s.HPWL()
    best_HPWL = current_HPWL    
    T = 500*current_HPWL
    cr = cooling_rate  
    final_temp=5e5 * (current_HPWL/s.num_cells)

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
    print("Best state:", best_state.data)