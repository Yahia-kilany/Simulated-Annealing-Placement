def get_tile_type(x, y):
    MasterTile = [
        ["T0", "T1", "T0", "T2", "T0"],  # Row 0
        ["T1", "T0", "T1", "T0", "T1"],  # Row 1
        ["T0", "T2", "T3", "T0", "T2"],  # Row 2
        ["T1", "T0", "T1", "T0", "T0"],  # Row 3
        ["T0", "T0", "T0", "T0", "T0"]   # Row 4
    ]
    
    # Convert (x, y) to repeating indices
    if(x < 1 or y < 1):
        raise ValueError("Coordinates must be positive integers.")
    row = (y - 1) % 5
    col = (x - 1) % 5
    
    return MasterTile[row][col]

