import random
from typing import List, Tuple
from .common import get_valid_neighbors, DIRECTIONS

def generate_dfs(maze):
    """
    Generates a maze using the Iterative Depth-First Search (DFS) algorithm.
    
    This implementation uses an explicit stack to avoid recursion limit issues on large grids.
    It simulates the recursive backtracking process:
    1. Mark current cell as visited.
    2. Randomly choose an unvisited neighbor.
    3. Remove the wall between current and neighbor.
    4. Move to neighbor and repeat.
    5. If no neighbors, backtrack (pop from stack).
    """
    start_row, start_col = 0, 0
    maze.get_cell(start_row, start_col).visited = True
    
    # Stack stores coordinates (row, col) of the path
    stack = [(start_row, start_col)]
    
    while stack:
        r, c = stack[-1] # Peek at the current cell
        
        # Get unvisited neighbors
        neighbors = get_valid_neighbors(maze, r, c, check_visited=True, want_visited=False)
        
        if neighbors:
            nr, nc, wall, opp_wall = random.choice(neighbors)
            
            # Break walls physically in the grid data structure
            setattr(maze.get_cell(r, c), wall, False)
            setattr(maze.get_cell(nr, nc), opp_wall, False)
            
            maze.get_cell(nr, nc).visited = True
            
            # Visual update
            maze.draw_cell(r, c)
            maze.draw_cell(nr, nc)
            
            stack.append((nr, nc))
        else:
            # Dead end reached, backtrack to previous cell
            stack.pop()

def generate_prims(maze):
    """
    Generates a maze using a simplified version of Prim's Algorithm.
    
    1. Start with a random cell, mark as visited.
    2. Add all walls of that cell to a wall list.
    3. While the wall list is not empty:
       a. Pick a random wall from the list.
       b. If the wall connects a visited cell to an unvisited cell:
          i. Break the wall.
          ii. Mark the unvisited cell as visited.
          iii. Add the new cell's walls to the list.
    """
    start_row = random.randint(0, maze.num_rows - 1)
    start_col = random.randint(0, maze.num_cols - 1)
    maze.get_cell(start_row, start_col).visited = True
    
    # Walls list stores tuples: (row, col, direction_index)
    # This represents a potential connection from (row, col) in a specific direction.
    walls = []
    _add_walls(maze, start_row, start_col, walls)
    
    while walls:
        wall_info = random.choice(walls)
        walls.remove(wall_info)
        
        r, c, dir_idx = wall_info
        dr, dc, wall, opp_wall = DIRECTIONS[dir_idx]
        
        nr, nc = r + dr, c + dc
        
        if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
            cell_n = maze.get_cell(nr, nc)
            if not cell_n.visited:
                # Connect visited (r, c) to unvisited (nr, nc)
                setattr(maze.get_cell(r, c), wall, False)
                setattr(cell_n, opp_wall, False)
                
                cell_n.visited = True
                maze.draw_cell(r, c)
                maze.draw_cell(nr, nc)
                
                # Add new walls from the newly visited neighbor
                _add_walls(maze, nr, nc, walls)

def _add_walls(maze, r, c, walls):
    """
    Helper to add all valid walls of a cell (r, c) to the processing list.
    """
    for i, (dr, dc, _, _) in enumerate(DIRECTIONS):
        nr, nc = r + dr, c + dc
        if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
            if not maze.get_cell(nr, nc).visited:
                walls.append((r, c, i))

def generate_hunt_and_kill(maze):
    """
    Generates a maze using the Hunt-and-Kill algorithm.
    
    This algorithm typically creates mazes with long winding corridors and fewer dead ends.
    It alternates between two phases:
    1. Walk Phase: Perform a random walk (like DFS) until hitting a dead end.
    2. Hunt Phase: Scan the grid (usually top-left to bottom-right) for an unvisited cell
       that is adjacent to a visited cell. Connect to it, and restart the Walk Phase from there.
    """
    # Start Walk Phase at a random position
    curr = (random.randint(0, maze.num_rows - 1), random.randint(0, maze.num_cols - 1))
    
    while curr:
        r, c = curr
        maze.get_cell(r, c).visited = True
        
        neighbors = get_valid_neighbors(maze, r, c, check_visited=True, want_visited=False)
        
        if neighbors:
            # Walk Phase: Continue random walk
            nr, nc, wall, opp_wall = random.choice(neighbors)
            setattr(maze.get_cell(r, c), wall, False)
            setattr(maze.get_cell(nr, nc), opp_wall, False)
            
            maze.draw_cell(r, c)
            maze.draw_cell(nr, nc)
            curr = (nr, nc)
        else:
            # Hunt Phase: Scan for a valid re-entry point
            curr = None
            # Scan grid row by row
            for hr in range(maze.num_rows):
                for hc in range(maze.num_cols):
                    cell = maze.get_cell(hr, hc)
                    if not cell.visited:
                        # Found unvisited cell, check if it has a visited neighbor to connect to
                        visited_neighbors = get_valid_neighbors(maze, hr, hc, check_visited=True, want_visited=True)
                        if visited_neighbors:
                            hnr, hnc, hwall, hopp_wall = random.choice(visited_neighbors)
                            
                            # Connect the unvisited "hunted" cell to the visited neighbor
                            setattr(cell, hwall, False)
                            setattr(maze.get_cell(hnr, hnc), hopp_wall, False)
                            
                            maze.draw_cell(hr, hc)
                            maze.draw_cell(hnr, hnc)
                            
                            # Restart Walk Phase from this new location
                            curr = (hr, hc)
                            break
                if curr: break