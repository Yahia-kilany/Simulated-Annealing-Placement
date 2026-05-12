#include "Parser.h"
#include "SimAnneal.h"
#include "MasterTile.h"
#include <iostream>
#include <chrono>
#include <map>

void print_grid(const State& s) {
    std::map<std::pair<int, int>, int> pos_to_cell;
    for (int i = 1; i <= s.num_cells; ++i) {
        pos_to_cell[{s.placement[i].x, s.placement[i].y}] = i;
    }

    for (int y = 0; y < s.rows; ++y) {
        for (int x = 0; x < s.cols; ++x) {
            bool is_perimeter = (x == 0 || x == s.cols - 1 || y == 0 || y == s.rows - 1);
            auto it = pos_to_cell.find({x, y});
            if (it != pos_to_cell.end()) {
                if (is_perimeter) {
                    std::cout << "P ";
                } else {
                    std::cout << get_tile_type(x, y) << " ";
                }
            } else {
                std::cout << ". ";
            }
        }
        std::cout << "\n";
    }
}

int main(int argc, char* argv[]) {
    std::string filename;
	float cooling_rate = 0.9;
    if (argc > 1) {
        filename = argv[1];
    }
	if (argc > 2) {
		cooling_rate = std::stod(argv[2]);
	}

    auto start_time = std::chrono::high_resolution_clock::now();
    
    try {
        State s = parse_file(filename);
        long initial_hpwl = s.HPWL();
        std::cout << "Loaded: " << filename << std::endl;
        std::cout << "Initial HPWL: " << initial_hpwl << std::endl;
        sim_anneal(s, cooling_rate);

        std::cout << "  Initial HPWL : " << initial_hpwl << std::endl;
        std::cout << "  Best HPWL    : " << s.HPWL() << std::endl;

        print_grid(s); 

    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    auto end_time = std::chrono::high_resolution_clock::now();
    std::chrono::duration<double> diff = end_time - start_time;
    std::cout << "Total time: " << diff.count() << " seconds" << std::endl;

    return 0;
}
