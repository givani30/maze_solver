import time
import random
from typing import List, Tuple, Dict, Any
from cell import Cell
from graphics import Window
from algorithms.generators import generate_dfs, generate_prims, generate_hunt_and_kill
from algorithms.solvers import solve_dfs, solve_bfs, solve_astar

class Maze:
    """
    Manages the grid of cells, handles drawing/animation, and acts as the interface
    for generation and solving algorithms.
    """
    def __init__(
        self,
        x1: int,
        y1: int,
        num_rows: int,
        num_cols: int,
        cell_size_x: int,
        cell_size_y: int,
        win: Window | None = None,
        seed=None,
    ) -> None:
        self.x1 = x1
        self.y1 = y1
        self.num_rows = num_rows
        self.num_cols = num_cols
        self.cell_size_x = cell_size_x
        self.cell_size_y = cell_size_y
        self.__win = win
        self.__cells: List[List[Cell]] = []
        self.animation_delay = 0.01
        self.steps_per_frame = 1
        self.step_count = 0
        
        if seed is not None:
            random.seed(seed)

        self.__create_cells()

    def __create_cells(self):
        """Initializes the 2D grid of Cell objects."""
        self.__cells = [
            [Cell(self.__win) for _ in range(self.num_cols)] 
            for _ in range(self.num_rows)
        ]
        self.__draw_cells(animate=False)

    def get_cell(self, row, col) -> Cell:
        """Returns the cell at the given coordinates."""
        return self.__cells[row][col]

    def draw_cell(self, row: int, col: int, animate=True):
        """Public method to redraw a specific cell."""
        self.__draw_cell(row, col, animate)

    def __draw_cell(self, row: int, column: int, animate=True):
        """Draws a single cell and optionally triggers the animation loop."""
        if self.__win is None:
            return
        x1 = self.x1 + column * self.cell_size_x
        y1 = self.y1 + row * self.cell_size_y
        x2 = x1 + self.cell_size_x
        y2 = y1 + self.cell_size_y
        self.__cells[row][column].draw(x1, y1, x2, y2)
        if animate:
            self.__animate()

    def __draw_cells(self, animate=False):
        """Draws all cells in the grid."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                self.__draw_cell(row, col, animate=animate)

    def set_speed(self, delay: float, steps_per_frame: int = 1):
        """
        Configures animation speed.
        
        Args:
            delay: Seconds to sleep after each frame (can be 0).
            steps_per_frame: Number of logical steps to execute before redrawing (batching).
        """
        self.animation_delay = delay
        self.steps_per_frame = max(1, steps_per_frame)

    def animate(self):
        """Triggers a screen refresh if the batching threshold is met."""
        self.__animate()

    def __animate(self):
        if self.__win is None:
            return
        
        self.step_count += 1
        if self.step_count % self.steps_per_frame == 0:
            self.__win.redraw()
            if self.animation_delay > 0:
                time.sleep(self.animation_delay)

    def reset_maze(self):
        """Resets walls and visited status for all cells to their initial state."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                cell = self.__cells[row][col]
                cell.has_left_wall = True
                cell.has_right_wall = True
                cell.has_top_wall = True
                cell.has_bottom_wall = True
                cell.visited = False
        
        if self.__win:
            self.__win.clear()
        self.__draw_cells(animate=False)

    def reset_visited(self):
        """Resets only the visited status (used before solving)."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                self.__cells[row][col].visited = False

    def clear_solution(self):
        """Clears the solution path from the screen but keeps the maze structure."""
        self.reset_visited()
        if self.__win:
            self.__win.clear()
        self.__draw_cells(animate=False)

    def generate(self, algorithm="DFS"):
        """
        Generates a new maze using the specified algorithm.
        
        Algorithms: "DFS", "Prims", "HuntAndKill"
        """
        self.reset_maze()
        
        if algorithm == "DFS":
            generate_dfs(self)
        elif algorithm == "Prims":
            generate_prims(self)
        elif algorithm == "HuntAndKill":
            generate_hunt_and_kill(self)
            
        self.__break_entrance_and_exit()
        self.reset_visited()

    def solve(self, algorithm="DFS") -> Dict[str, Any]:
        """
        Solves the current maze using the specified algorithm.
        
        Algorithms: "DFS", "BFS", "A*"
        Returns: Dict with "success" (bool), "time" (float), and "steps" (int).
        """
        self.reset_visited()
        start_time = time.time()
        result = False
        steps = 0
        
        if algorithm == "DFS":
            result, steps = solve_dfs(self)
        elif algorithm == "BFS":
            result, steps = solve_bfs(self)
        elif algorithm == "A*":
            result, steps = solve_astar(self)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Ensure final frame is drawn
        if self.__win:
            self.__win.redraw()
        
        return {
            "success": result,
            "time": duration,
            "steps": steps
        }

    def __break_entrance_and_exit(self):
        """Removes the top wall of the start and bottom wall of the end cell."""
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        self.__cells[self.num_rows - 1][self.num_cols - 1].has_bottom_wall = False
        self.__draw_cell(self.num_rows - 1, self.num_cols - 1)
