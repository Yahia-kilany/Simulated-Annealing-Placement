
#include "Parser.h"
#include "MasterTile.h"
#include <fstream>
#include <sstream>
#include <iostream>
#include <random>
#include <time.h>
#include <set>
#include <iostream>

State parse_file(const std::string& filename) {
    std::ifstream infile(filename);
    if (!infile.is_open()) {
        throw std::runtime_error("Could not open file " + filename);
    }

    int num_cells, num_nets, rows, cols, num_pins;
    infile >> num_cells >> num_nets >> rows >> cols >> num_pins;

    std::vector<Point> placement(num_cells + 1);
    std::vector<std::string> cell_types(num_cells + 1);
    std::vector<int> pending_cells;

    for (int i = 0; i < num_cells; ++i) {
        std::string line;
        while (std::getline(infile, line) && line.empty()); //skip empty lines
        std::stringstream ss(line);
        
        int comp_id;
        ss >> comp_id;
        
        std::vector<std::string> tokens;
        std::string t;
        while (ss >> t) tokens.push_back(t);
		
        if (!tokens.empty() && tokens.back() == "P") {
			// Fixed pins 
			int x = std::stoi(tokens[0]);
            int y = std::stoi(tokens[1]);
            placement[comp_id] = {x, y};
            cell_types[comp_id] = "P";
        } else if (!tokens.empty()) {
			//cells of type 0,1,2,3
            cell_types[comp_id] = tokens[0].substr(1);
            pending_cells.push_back(comp_id);
        }
    }

    std::vector<std::vector<int>> nets(num_nets);
    for (int i = 0; i < num_nets; ++i) {
        int count;
        infile >> count;
        nets[i].resize(count);
        for (int j = 0; j < count; ++j) {
            infile >> nets[i][j];
        }
    }

    // Initial random placement
    std::set<std::pair<int, int>> occupied;
    for (int i = 0; i < num_pins; ++i) {
        if (cell_types[i] == "P") {
            occupied.insert({placement[i].x, placement[i].y});
        }
    }
	
    std::mt19937 gen(static_cast<unsigned int>(time(nullptr))); 
    std::uniform_int_distribution<int> dist_x(1, cols - 2);
    std::uniform_int_distribution<int> dist_y(1, rows - 2);

    for (int comp_id : pending_cells) {
        char target_type = cell_types[comp_id][0];
        while (true) {
            int x = dist_x(gen);
            int y = dist_y(gen);

            if (occupied.find({x, y}) != occupied.end()) continue;
            if (get_tile_type(x, y) == target_type) {
                placement[comp_id] = {x, y};
                occupied.insert({x, y});
                break;
            }
        }
    }
    return State(num_cells, num_nets, rows, cols, placement, nets, cell_types);
}
