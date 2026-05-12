# Structured ASIC Placement Tool

## Team

- Joudy El-Gayar
- Seif-Eldin Elwan
- Yahia Kilany

**Course:** CSCE330401 - Digital Design II (DD2)

---

## Overview

This project implements a **Simulated Annealing (SA)** placement tool for a Structured ASIC grid.
The goal is to minimize total wire length using **HPWL (Half-Perimeter Wire Length)**.

---

## Features

- Parses custom netlist format
- Handles fixed pins and movable cells
- Respects site-type constraints (T0–T3)
- Simulated Annealing optimization
- Outputs final placement grid

---

## Input

Text file containing:

- Grid size and number of cells/nets
- Fixed pin locations
- Cell types
- Net connections

---

## Attribution

- Simulated Annealing template taken from [CP-Algorithms](https://cp-algorithms.com/num_methods/simulated_annealing.html) and adapted for placement problem.
- makefile template taken from https://www.geeksforgeeks.org/cpp/makefile-in-c-and-its-applications/
