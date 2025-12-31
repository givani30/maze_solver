import heapq
from typing import Tuple
from .common import DIRECTIONS

def solve_dfs(maze) -> Tuple[bool, int]:
    """
    Solves the maze using Iterative Depth-First Search (DFS).
    
    This solver explores as deep as possible along each branch before backtracking.
    It returns a sub-optimal path but is memory efficient.
    
    Returns:
        Tuple[bool, int]: (Success status, Steps taken)
    """
    start = (0, 0)
    end = (maze.num_rows - 1, maze.num_cols - 1)
    
    maze.animate()
    steps = 0
    
    # Path Stack stores the current path state: (row, col, list_of_untried_neighbors)
    # We initialize it with the starting cell.
    start_cell = maze.get_cell(0, 0)
    start_cell.visited = True
    steps += 1
    
    path_stack = [(0, 0, _get_valid_move_neighbors(maze, 0, 0))]
    
    while path_stack:
        r, c, neighbors = path_stack[-1]
        
        if (r, c) == end:
            return True, steps
            
        # Try next available neighbor
        if neighbors:
            nr, nc = neighbors.pop(0) # Get next neighbor
            
            # Visualize Move (Green Line)
            maze.get_cell(r, c).draw_move(maze.get_cell(nr, nc))
            maze.animate()
            
            maze.get_cell(nr, nc).visited = True
            steps += 1
            
            # Push new state to stack
            path_stack.append((nr, nc, _get_valid_move_neighbors(maze, nr, nc)))
        else:
            # Backtrack: No more neighbors for current cell
            path_stack.pop()
            if path_stack:
                pr, pc, _ = path_stack[-1]
                # Visualize Undo (Grey Line) from Parent to Current
                # Note: draw_move(..., undo=True) draws a grey line over the green one.
                maze.get_cell(pr, pc).draw_move(maze.get_cell(r, c), undo=True)
                maze.animate()
                
    return False, steps

def _get_valid_move_neighbors(maze, r, c):
    """Returns valid, unvisited neighbors reachable from (r, c) (no walls in between)."""
    neighbors = []
    for dr, dc, wall, opp_wall in DIRECTIONS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
            if not maze.get_cell(nr, nc).visited:
                # Check if wall exists between current and neighbor
                if not getattr(maze.get_cell(r, c), wall):
                    neighbors.append((nr, nc))
    return neighbors

def solve_bfs(maze) -> Tuple[bool, int]:
    """
    Solves the maze using Breadth-First Search (BFS).
    
    BFS explores all neighbor nodes at the present depth prior to moving on to 
    nodes at the next depth level. It guarantees the shortest path in an unweighted grid.
    """
    queue = [(0, 0)]
    came_from = {} # Maps node -> parent node to reconstruct path
    maze.get_cell(0, 0).visited = True
    steps = 0
    
    found = False
    end = (maze.num_rows - 1, maze.num_cols - 1)
    
    while queue:
        maze.animate()
        r, c = queue.pop(0)
        steps += 1
        
        if (r, c) == end:
            found = True
            break
            
        for dr, dc, wall, _ in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
                # Check bounds, visited status, and walls
                if not maze.get_cell(nr, nc).visited and not getattr(maze.get_cell(r, c), wall):
                    maze.get_cell(nr, nc).visited = True
                    came_from[(nr, nc)] = (r, c)
                    queue.append((nr, nc))
                    
                    # Visualize Search Front (Grey trace)
                    maze.get_cell(r, c).draw_move(maze.get_cell(nr, nc), undo=True)
    
    if found:
        _reconstruct_path(maze, came_from, end)
        return True, steps
    return False, steps

def solve_astar(maze) -> Tuple[bool, int]:
    """
    Solves the maze using A* (A-Star) algorithm.
    
    A* is an informed search algorithm that uses a heuristic function to guide the search.
    It combines the cost to reach the node (g) and estimated cost to goal (h).
    f(n) = g(n) + h(n)
    """
    start = (0, 0)
    end = (maze.num_rows - 1, maze.num_cols - 1)
    
    # Priority Queue stores tuples: (f_score, row, col)
    # Ordered by f_score (lowest first)
    open_set = []
    heapq.heappush(open_set, (0, start[0], start[1]))
    
    came_from = {}
    g_score = {start: 0}
    f_score = {start: _heuristic(start, end)}
    
    open_set_hash = {start} # Set for fast lookup of what's in queue
    steps = 0
    
    while open_set:
        maze.animate()
        current = heapq.heappop(open_set)
        r, c = current[1], current[2]
        curr_node = (r, c)
        open_set_hash.discard(curr_node)
        
        if not maze.get_cell(r, c).visited:
            maze.get_cell(r, c).visited = True
            steps += 1
            
        if curr_node == end:
            _reconstruct_path(maze, came_from, end)
            return True, steps
            
        for dr, dc, wall, _ in DIRECTIONS:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)
            
            if 0 <= nr < maze.num_rows and 0 <= nc < maze.num_cols:
                # Check walls
                if not getattr(maze.get_cell(r, c), wall):
                    tentative_g = g_score[curr_node] + 1
                    
                    if tentative_g < g_score.get(neighbor, float('inf')):
                        # Found a better path to neighbor
                        came_from[neighbor] = curr_node
                        g_score[neighbor] = tentative_g
                        f_score[neighbor] = tentative_g + _heuristic(neighbor, end)
                        
                        if neighbor not in open_set_hash:
                            heapq.heappush(open_set, (f_score[neighbor], nr, nc))
                            open_set_hash.add(neighbor)
                            
                            # Visualize consideration (Faint Grey Line)
                            maze.get_cell(r, c).draw_move(maze.get_cell(nr, nc), undo=True)

    return False, steps

def _heuristic(p1, p2):
    """Manhattan distance heuristic for grid-based pathfinding."""
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

def _reconstruct_path(maze, came_from, current):
    """Backtracks from end to start using came_from map to draw the final solution path."""
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
    path.append((0, 0))
    path.reverse()
    
    # Draw the final path in Green
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i+1]
        maze.get_cell(r1, c1).draw_move(maze.get_cell(r2, c2))
        maze.animate()