#include "MasterTile.h"
#include <stdexcept>

char get_tile_type(int x, int y) {
    static const char MasterTile[5][5] = {
        {'0', '1', '0', '2', '0'},
        {'1', '0', '1', '0', '1'},
        {'0', '2', '3', '0', '2'},
        {'1', '0', '1', '0', '0'},
        {'0', '0', '0', '0', '0'}
    };

    if (x < 1 || y < 1) {
        throw std::invalid_argument("Coordinates must be positive integers.");
    }
    int row = (y - 1) % 5;
    int col = (x - 1) % 5;

    return MasterTile[row][col];
}
