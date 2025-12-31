from typing import List, Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from maze import Maze

# Directions: (row_change, col_change, wall_of_current, wall_of_neighbor)
DIRECTIONS = [
    (-1, 0, "has_top_wall", "has_bottom_wall"),    # Up
    (1, 0, "has_bottom_wall", "has_top_wall"),     # Down
    (0, -1, "has_left_wall", "has_right_wall"),    # Left
    (0, 1, "has_right_wall", "has_left_wall"),     # Right
]

def get_valid_neighbors(maze: 'Maze', row: int, col: int, check_visited: bool = True, want_visited: bool = False) -> List[Tuple[int, int, str, str]]:
    """
    Returns a list of (next_r, next_c, wall_current, wall_next) for valid neighbors.
    """
    neighbors = []
    for dr, dc, wall, opp_wall in DIRECTIONS:
        nr, nc = row + dr, col + dc
        
        if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
            if check_visited:
                cell = maze.get_cell(nr, nc)
                if cell.visited == want_visited:
                    neighbors.append((nr, nc, wall, opp_wall))
            else:
                neighbors.append((nr, nc, wall, opp_wall))
                
    return neighbors
