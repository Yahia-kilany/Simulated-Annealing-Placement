#ifndef TYPES_H
#define TYPES_H

#include <vector>
#include <string>

struct Point {
    int x, y;
    bool operator==(const Point& other) const {
        return x == other.x && y == other.y;
    }
};

struct BBox {
    int xmin, xmax, ymin, ymax;
    int hpwl() const {
        return (xmax - xmin) + (ymax - ymin);
    }
};

struct MoveProposal {
    int kind; // 0 for move, 1 for swap
    int c1;
    int c2;
    Point old1;
    Point old2;
    Point new1;
    Point new2;
};

#endif
