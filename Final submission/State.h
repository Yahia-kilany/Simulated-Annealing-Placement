#ifndef STATE_H
#define STATE_H

#include <vector>
#include <random>
#include "types.h"

class State {
public:
    int num_cells;
    int num_nets;
    int rows, cols;
    std::vector<Point> placement; // indexed by cell_id
    std::vector<int> grid;        // flattened (rows * cols), stores cell_id or -1
    std::vector<std::vector<int>> nets; // net_id -> list of cell_ids
    std::vector<std::vector<int>> cell_to_nets; // cell_id -> list of net_ids
    std::vector<BBox> net_boxes;
    std::vector<int> interior_cells;
    std::vector<std::vector<Point>> tile_buckets; // bucket[tile_type - '0']
    long _hpwl;

    State(int num_cells, int num_nets, int rows, int cols,
          const std::vector<Point>& init_placement,
          const std::vector<std::vector<int>>& nets,
          const std::vector<std::string>& cell_types);

    long HPWL() const { return _hpwl; }
    
   bool propose_move(MoveProposal& prop, std::mt19937& gen, int max_range = -1);
    long  delta_hpwl(const MoveProposal& prop, std::vector<std::pair<int, BBox>>& new_boxes);
    void apply_move(const MoveProposal& prop, const std::vector<std::pair<int, BBox>>& new_boxes, long delta);

private:
    void compute_net_box(int net_id, BBox& box);
};

#endif
