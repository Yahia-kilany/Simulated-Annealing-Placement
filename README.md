# Structured ASIC Placement Tool

This project implements a high-performance **Simulated Annealing (SA)** placement tool for a Structured ASIC fabric, designed to minimize the total wire length (HPWL).

## Repository Structure

```text
.
├── Final submission/        # Main C++ implementation
│   ├── Makefile            # Build script
│   ├── MasterTile.cpp/h    # Master Tile logic & grid definitions
│   ├── Parser.cpp/h        # Netlist parser
│   ├── SimAnneal.cpp/h     # SA algorithm (Basic & Optimized)
│   ├── State.cpp/h         # Placement state & HPWL calculation
│   ├── main.cpp            # Entry point
│   ├── visualize.py        # Python visualization (Matplotlib)
│   ├── tests/              # Example netlists (Small to Extreme)
│   └── docs/               # Project documentation & reports
├── past version using python/ # old implementation (Reference only)
├── requirements.txt         # Dependencies for visualize.py
└── README.md                
```

## Introduction

The objective is to develop a simulated annealing-based placer for a Structured ASIC fabric composed of a fixed grid of repeating Master Tiles. Each Master Tile contains a scrambled pattern of four distinct cell types (T0-T3), surrounded by a dedicated perimeter for pins.

## Fabric & Architecture

*   **Total Grid Size:** Generally `rows x cols` (e.g., 52x52; Rows 0-51, Columns 0-51).
*   **The Perimeter (Pins):** Row 0, Row 51, Col 0, and Col 51 are reserved exclusively for **Fixed Pins**. No design cells may be placed here.
*   **The Core (Design Cells):** The internal area (e.g., Rows 1-50, Columns 1-50) is the placement area composed of a grid of Master Tiles.
*   **The Master Tile:** A 5x5 block of sites with a distribution of four types:
    *   **Type 0 (60%):** 15 sites/tile
    *   **Type 1 (25%):** 6 sites/tile
    *   **Type 2 (10%):** 3 sites/tile
    *   **Type 3 (5%):** 1 site/tile
*   **Cost Metric:** HPWL (Half-Perimeter Wire Length) of the smallest bounding box containing all pins for a net.

### Master Tile Design
The core site type at (x, y) for 1 <= x, y <= 50 is determined by: `MasterTile[(y-1) % 5][(x-1) % 5]`.

| | Col 0 | Col 1 | Col 2 | Col 3 | Col 4 |
|---|---|---|---|---|---|
| **Row 0** | T0 | T1 | T0 | T2 | T0 |
| **Row 1** | T1 | T0 | T1 | T0 | T1 |
| **Row 2** | T0 | T2 | T3 | T0 | T2 |
| **Row 3** | T1 | T0 | T1 | T0 | T0 |
| **Row 4** | T0 | T0 | T0 | T0 | T0 |

## Input Netlist Format

The input file follows a specific three-section format:

### 1. Global Header
`[NumCells] [NumNets] [ny] [nx] [NumFixedPins]`
Example: `213 207 52 52 20`

### 2. Component Definitions
*   **Fixed Pins:** `[ID] [X_Coord] [Y_Coord] P`
*   **Movable Cells:** `[ID] [Type]` (Types: T0, T1, T2, T3)

### 3. Net Connectivity
`[NumAttached] [ID_1] [ID_2] ... [ID_n]`

## Cooling Schedule

*   **Initial Temperature:** $500 \times \text{Initial Cost}$
*   **Final Temperature:** $5 \times 10^{-5} \times \frac{\text{Initial Cost}}{\text{Number of Nets}}$
*   **Next Temperature:** $T_{next} = CR \times T_{current}$ (Common CR: 0.85, 0.9, 0.95, 0.98)
*   **Moves per Temperature:** $20 \times \text{Number of Cells}$

## Implementation

The tool is implemented in **C++17** and features two optimization modes:
1.  **Basic Mode:** Standard simulated annealing with global swap/move proposals.
2.  **Optimized Mode:** Incorporates range-limited moves that tighten as temperature decreases (Global -> 15-cell range -> 5-cell range).

### Build Instructions
```bash
cd "Final submission"
make
```

### Running the Placer
```bash
./placer <filename> [cooling_rate] [mode]
```
*   `filename`: Path to input netlist (e.g., `tests/design_1_small.txt`).
*   `cooling_rate`: Float between 0 and 1 (default: 0.9).
*   `mode`: `basic` or `optimized` (default: `basic`).

### Console Output
The tool provides real-time feedback during execution:
*   **Initialization:** Prints initial temperature and target final temperature.
*   **Annealing Logs:** For each iteration, it displays:
    *   `Iter`: Current iteration number.
    *   `T`: Current temperature.
    *   `Range`: (Optimized mode only) Current search window for moves.
    *   `Current HPWL`: HPWL of the current placement.
    *   `Best HPWL`: The best (lowest) HPWL found so far.
*   **ASCII Visualization:** Upon completion, a character-based grid is printed to the console:
    *   `P`: Fixed Pin
    *   `0-3`: Logic Cell of Type T0-T3
    *   `.`: Empty site

### File Outputs
*   `placement_initial.txt`: Random initial state.
*   `placement_final.txt`: Best placement found.
*   `stats.txt`: Summary of run parameters and performance.

## Visualization

A Python script `visualize.py` generates high-quality plots of the placement.

### Prerequisites
```bash
pip install -r requirements.txt
```

### Usage
```bash
cd "Final submission"
python3 visualize.py
```

## Project History

1.  **Final Submission (C++):** Optimized C++ version for competitive performance and multi-mode support.
2.  **Past Version (Python):** Initial proof-of-concept. Slower and lacks optimized range-limiting and advanced visualization.

## Team

- Joudy El-Gayar
- Seif-Eldin Elwan
- Yahia Kilany

**Course:** CSCE330401 - Digital Design II (DD2)

## Attribution

- Simulated Annealing template taken from [CP-Algorithms](https://cp-algorithms.com/num_methods/simulated_annealing.html) and adapted for placement problem.
- makefile template taken from https://www.geeksforgeeks.org/cpp/makefile-in-c-and-its-applications/
