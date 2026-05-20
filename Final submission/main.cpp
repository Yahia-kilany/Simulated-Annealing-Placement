#include "Parser.h"
#include "SimAnneal.h"
#include "MasterTile.h"

#include <iostream>
#include <chrono>
#include <map>
#include <fstream>

void print_grid(const State& s) {

    std::map<std::pair<int, int>, int> pos_to_cell;

    for (int i = 0; i < s.num_cells; ++i) {
        pos_to_cell[{s.placement[i].x, s.placement[i].y}] = i;
    }

    for (int y = 0; y < s.rows; ++y) {

        for (int x = 0; x < s.cols; ++x) {

            bool is_perimeter =
                (x == 0 || x == s.cols - 1 ||
                 y == 0 || y == s.rows - 1);

            auto it = pos_to_cell.find({x, y});

            if (it != pos_to_cell.end()) {

                if (is_perimeter) {
                    std::cout << "P ";
                }
                else {
                    std::cout << get_tile_type(x, y) << " ";
                }

            }
            else {
                std::cout << ". ";
            }
        }

        std::cout << "\n";
    }
}


void export_placement(const State& s, const std::string& out_file) {

    std::ofstream fout(out_file);

    for (int i = 0; i < s.num_cells; i++) {

        int x = s.placement[i].x;
        int y = s.placement[i].y;

        std::string type;

        bool is_pin =
            (x == 0 || x == s.cols - 1 ||
             y == 0 || y == s.rows - 1);

        if (is_pin)
            type = "P";
        else
            type = std::string("T") + get_tile_type(x, y);

        fout << i << " "
             << x << " "
             << y << " "
             << type << "\n";
    }

    fout.close();
}


int main(int argc, char* argv[]) {

    if (argc < 2) {
        std::cerr << "Usage: ./main-3 <design_file> [cooling_rate]\n";
        return 1;
    }

    std::string filename = argv[1];

    double cooling_rate = 0.9;

    if (argc > 2) {
        cooling_rate = std::stod(argv[2]);
    }
    std::string mode = "basic";

if (argc > 3) {
    mode = argv[3];
}

    long initial_hpwl = 0;

    auto start_time = std::chrono::high_resolution_clock::now();

    try {

        State s = parse_file(filename);

        export_placement(s, "placement_initial.txt");

        initial_hpwl = s.HPWL();

        std::cout << "Loaded: " << filename << std::endl;
        std::cout << "Initial HPWL: " << initial_hpwl << std::endl;

        if (mode == "basic") {
    sim_anneal(s, cooling_rate);
}
else if (mode == "optimized") {
    sim_anneal_optimized(s, cooling_rate);
}
else {
    std::cerr << "Unknown mode. Use basic or optimized.\n";
    return 1;
}

std::cout << "Mode: " << mode << std::endl;
        export_placement(s, "placement_final.txt");

        std::cout << "\n";
        std::cout << "Initial HPWL : " << initial_hpwl << std::endl;
        std::cout << "Final HPWL   : " << s.HPWL() << std::endl;

        print_grid(s);

        auto end_time = std::chrono::high_resolution_clock::now();

        std::chrono::duration<double> diff =
            end_time - start_time;

        std::cout << "\n";
        std::cout << "Total runtime: "
                  << diff.count()
                  << " seconds" << std::endl;

        std::ofstream stats("stats.txt");

        stats << filename << std::endl;
        stats << cooling_rate << std::endl;
        stats << mode << std::endl;
        stats << initial_hpwl << std::endl;
        stats << s.HPWL() << std::endl;
        stats << diff.count() << std::endl;

        stats.close();

    }
    catch (const std::exception& e) {

        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    return 0;
}
