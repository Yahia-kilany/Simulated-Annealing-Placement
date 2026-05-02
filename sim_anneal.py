import random
import math
import time

class State:
    def __init__(self, data=None):
        #initial data
        self.data = data

    def next(self):
        # Create a neighboring state
        s_next = State.__new__(State)   
        s_next.data = self.data[:] 
        # Modify s_next.data to create a neighbor (swap two cells)

        return s_next

    def HPWL(self):
        # HPWL function 
        return 


def acceptance_probability(HPWL, HPWL_next, T):
    if HPWL_next < HPWL:
        return True
    else:
        prob = math.exp(-(HPWL_next - HPWL) / T)
        return random.random() < prob


def sim_anneal(initial_state=None, initial_temp=10000.0, cooling_rate=0.995):
    random.seed(time.time())

    s = State(data=initial_state)
    best = s

    T = initial_temp   # Initial temperature
    cr = cooling_rate  # Cooling rate 
    HPWL = s.HPWL()
    HPWL_best = HPWL

    while T > 0.1:
        s_next = s.next()
        HPWL_next = s_next.HPWL()
        if acceptance_probability(HPWL, HPWL_next, T):
            s = s_next
            HPWL = HPWL_next

            if HPWL_next < HPWL_best:
                best = s
                HPWL_best = HPWL_next

        T *= cr

    return HPWL_best, best


# Run example
if __name__ == "__main__":
    best_hpwl, best_state = sim_anneal()
    print("Best HPWL:", best_hpwl)
    print("Best state:", best_state.data)