#include "State.h"
#include "MasterTile.h"

#include <algorithm>
#include <cmath>

State::State(int num_cells, int num_nets, int rows, int cols,
             const std::vector<Point>& init_placement,
             const std::vector<std::vector<int>>& nets,
             const std::vector<std::string>& cell_types)
    : num_cells(num_cells),
      num_nets(num_nets),
      rows(rows),
      cols(cols),
      placement(init_placement),
      nets(nets) {

    
    grid.assign(rows * cols, -1);

    
    cell_to_nets.resize(num_cells + 1);

    for (int net_id = 0; net_id < num_nets; ++net_id) {
        for (int cell_id : nets[net_id]) {
            cell_to_nets[cell_id].push_back(net_id);
        }
    }

    
    tile_buckets.resize(4); 

    for (int x = 1; x < cols - 1; ++x) {
        for (int y = 1; y < rows - 1; ++y) {

            char t = get_tile_type(x, y);

            tile_buckets[t - '0'].push_back({x, y});
        }
    }

    
    for (int i = 0; i < num_cells; ++i) {

        Point p = placement[i];

        grid[p.y * cols + p.x] = i;

        
        if (p.x >= 1 && p.x <= cols - 2 &&
            p.y >= 1 && p.y <= rows - 2) {

            if (cell_types[i] != "P") {
                interior_cells.push_back(i);
            }
        }
    }

    
    net_boxes.resize(num_nets);

    _hpwl = 0;

    for (int net_id = 0; net_id < num_nets; ++net_id) {

        compute_net_box(net_id, net_boxes[net_id]);

        _hpwl += net_boxes[net_id].hpwl();
    }
}


void State::compute_net_box(int net_id, BBox& box) {

    bool first = true;

    for (int cell_id : nets[net_id]) {

        Point p = placement[cell_id];

        if (first) {

            box.xmin = box.xmax = p.x;
            box.ymin = box.ymax = p.y;

            first = false;
        }
        else {

            box.xmin = std::min(box.xmin, p.x);
            box.xmax = std::max(box.xmax, p.x);

            box.ymin = std::min(box.ymin, p.y);
            box.ymax = std::max(box.ymax, p.y);
        }
    }
}


bool State::propose_move(MoveProposal& prop,
                         std::mt19937& gen,
                         int max_range) {

    if (interior_cells.empty())
        return false;

   
    std::uniform_int_distribution<int>
        dist_cell(0, interior_cells.size() - 1);

    int c1 = interior_cells[dist_cell(gen)];

    Point old1 = placement[c1];

    char t = get_tile_type(old1.x, old1.y);

    
    const auto& candidates = tile_buckets[t - '0'];

    if (candidates.empty())
        return false;

    std::uniform_int_distribution<int>
        dist_cand(0, candidates.size() - 1);

    Point new1;

    bool found = false;

    
    for (int attempt = 0; attempt < 50; attempt++) {

        new1 = candidates[dist_cand(gen)];

        
        if (new1.x == old1.x &&
            new1.y == old1.y)
            continue;

        
        if (max_range > 0) {

            int dx = std::abs(new1.x - old1.x);
            int dy = std::abs(new1.y - old1.y);

            
            if (dx > max_range || dy > max_range)
                continue;
        }

        found = true;
        break;
    }

    
    if (!found)
        return false;

    int c2 = grid[new1.y * cols + new1.x];

    prop.c1 = c1;

    prop.old1 = old1;
    prop.new1 = new1;

    
    if (c2 == -1) {

        prop.kind = 0;

        prop.c2 = -1;
    }
    
    else {

        prop.kind = 1;

        prop.c2 = c2;

        prop.old2 = placement[c2];
        prop.new2 = old1;
    }

    return true;
}


long State::delta_hpwl(const MoveProposal& prop,
                       std::vector<std::pair<int, BBox>>& new_boxes) {

    static std::vector<int> dirty;

    dirty.clear();

    
    for (int net_id : cell_to_nets[prop.c1]) {
        dirty.push_back(net_id);
    }

    
    if (prop.kind == 1) {

        for (int net_id : cell_to_nets[prop.c2]) {
            dirty.push_back(net_id);
        }
    }

    
    std::sort(dirty.begin(), dirty.end());

    dirty.erase(
        std::unique(dirty.begin(), dirty.end()),
        dirty.end()
    );

    long delta = 0;

    new_boxes.clear();

    for (int net_id : dirty) {

        const BBox& old_bb = net_boxes[net_id];

        delta -= old_bb.hpwl();

        BBox new_bb;

        bool first = true;

        for (int cell_id : nets[net_id]) {

            Point p;

            if (cell_id == prop.c1)
                p = prop.new1;

            else if (prop.kind == 1 &&
                     cell_id == prop.c2)
                p = prop.new2;

            else
                p = placement[cell_id];

            if (first) {

                new_bb.xmin = new_bb.xmax = p.x;
                new_bb.ymin = new_bb.ymax = p.y;

                first = false;
            }
            else {

                new_bb.xmin = std::min(new_bb.xmin, p.x);
                new_bb.xmax = std::max(new_bb.xmax, p.x);

                new_bb.ymin = std::min(new_bb.ymin, p.y);
                new_bb.ymax = std::max(new_bb.ymax, p.y);
            }
        }

        new_boxes.push_back({net_id, new_bb});

        delta += new_bb.hpwl();
    }

    return delta;
}


void State::apply_move(
        const MoveProposal& prop,
        const std::vector<std::pair<int, BBox>>& new_boxes,
        long delta) {

    
    grid[prop.old1.y * cols + prop.old1.x] = -1;

    
    placement[prop.c1] = prop.new1;

    grid[prop.new1.y * cols + prop.new1.x] = prop.c1;

    
    if (prop.kind == 1) {

        placement[prop.c2] = prop.new2;

        grid[prop.new2.y * cols + prop.new2.x] = prop.c2;
    }

    
    for (const auto& item : new_boxes) {
        net_boxes[item.first] = item.second;
    }

    
    _hpwl += delta;
}