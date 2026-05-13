#ifndef SIM_ANNEAL_H
#define SIM_ANNEAL_H

#include "State.h"

void sim_anneal(State& s, double cooling_rate = 0.95);
void sim_anneal_optimized(State& s, double cooling_rate = 0.95);

#endif
