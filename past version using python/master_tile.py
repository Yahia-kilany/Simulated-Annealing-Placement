def get_tile_type(x, y):
    MasterTile = [
        ["0", "1", "0", "2", "0"],  # Row 0
        ["1", "0", "1", "0", "1"],  # Row 1
        ["0", "2", "3", "0", "2"],  # Row 2
        ["1", "0", "1", "0", "0"],  # Row 3
        ["0", "0", "0", "0", "0"]   # Row 4
    ]
    
    # Convert (x, y) to repeating indices
    if(x < 1 or y < 1):
        raise ValueError("Coordinates must be positive integers.")
    row = (y - 1) % 5
    col = (x - 1) % 5
    
    return MasterTile[row][col]

