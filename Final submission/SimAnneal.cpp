#include "SimAnneal.h"
#include <cmath>
#include <iostream>
#include <random>
#include <chrono>
#include <iomanip>

void sim_anneal(State& s, double cooling_rate) {
    std::mt19937 gen(static_cast<unsigned int>(time(nullptr)));
    std::uniform_real_distribution<double> dist_01(0.0, 1.0);

    long current_hpwl = s.HPWL();
    long best_hpwl = current_hpwl;
    std::vector<Point> best_placement = s.placement;

    double T = 500 * current_hpwl;
    double T_final = 5e-5 * current_hpwl / s.num_nets;
    
    std::cout << std::fixed << std::setprecision(6);
    std::cout << "Initial T: " << T << "  Final T: " << T_final << std::endl;

    int iterations = 0;
    int moves_per_T = 20 * s.num_cells;
    
    std::vector<std::pair<int, BBox>> new_boxes;
    new_boxes.reserve(s.num_nets); // All the nets can change in the worst case

    while (T > T_final) {
        for (int i = 0; i < moves_per_T; ++i) {
            MoveProposal prop;
            if (!s.propose_move(prop, gen)) continue;

            long d = s.delta_hpwl(prop, new_boxes);

            if (d < 0 || dist_01(gen) < std::exp(-static_cast<double>(d) / T)) {
                s.apply_move(prop, new_boxes, d);
                current_hpwl += d;
                if (current_hpwl < best_hpwl) {
                    best_hpwl = current_hpwl;
                    best_placement = s.placement;
                }
            }
        }
        T *= cooling_rate;
        iterations++;
        std::cout << "Iter " << std::setw(4) << iterations << "  T: " << std::setw(10) << T 
                  << "  Current HPWL: " << std::setw(10) << current_hpwl 
                  << "  Best HPWL: " << std::setw(10) << best_hpwl << std::endl;
    }

    std::cout << "Iterations: " << iterations << std::endl;
    s.placement = best_placement; 
}

void sim_anneal_optimized(State& s, double cooling_rate) {
    std::mt19937 gen(static_cast<unsigned int>(time(nullptr)));
    std::uniform_real_distribution<double> dist_01(0.0, 1.0);

    long current_hpwl = s.HPWL();
    long best_hpwl = current_hpwl;
    std::vector<Point> best_placement = s.placement;

    double T_initial = 500 * current_hpwl;
    double T = T_initial;
    double T_final = 5e-5 * current_hpwl / s.num_nets;

    std::cout << std::fixed << std::setprecision(6);
    std::cout << "Optimized SA: Range-Limited Moves\n";
    std::cout << "Initial T: " << T << "  Final T: " << T_final << std::endl;

    int iterations = 0;
    int moves_per_T = 20 * s.num_cells;

    std::vector<std::pair<int, BBox>> new_boxes;
    new_boxes.reserve(s.num_nets);

    while (T > T_final) {

        double progress = 1.0 - (T / T_initial);

        int max_range;

        if (progress < 0.33)
            max_range = -1;      // early stage: global movement
        else if (progress < 0.66)
            max_range = 15;      // middle stage: medium range
        else
            max_range = 5;       // late stage: local refinement

        for (int i = 0; i < moves_per_T; ++i) {
            MoveProposal prop;

            if (!s.propose_move(prop, gen, max_range))
                continue;

            long d = s.delta_hpwl(prop, new_boxes);

            if (d < 0 || dist_01(gen) < std::exp(-static_cast<double>(d) / T)) {
                s.apply_move(prop, new_boxes, d);
                current_hpwl += d;

                if (current_hpwl < best_hpwl) {
                    best_hpwl = current_hpwl;
                    best_placement = s.placement;
                }
            }
        }

        T *= cooling_rate;
        iterations++;

        std::cout << "Iter " << std::setw(4) << iterations
                  << "  T: " << std::setw(10) << T
                  << "  Range: " << std::setw(4) << max_range
                  << "  Current HPWL: " << std::setw(10) << current_hpwl
                  << "  Best HPWL: " << std::setw(10) << best_hpwl
                  << std::endl;
    }

    std::cout << "Iterations: " << iterations << std::endl;

    s.placement = best_placement;
}