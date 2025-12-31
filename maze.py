import time
import random
from cell import Cell
from graphics import Window


class Maze:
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
        self.__cells = [
            [Cell(self.__win) for _ in range(num_cols)] for _ in range(num_rows)
        ]
        self.__draw_cells()
        self.__break_entrance_and_exit()
        if seed is not None:
            random.seed(seed)
        self.__break_walls_r(0, 0)
        self.__reset_cells_visited()

    def __draw_cell(self, row: int, column: int):
        if self.__win is None:
            return
        x1 = self.x1 + column * self.cell_size_x
        y1 = self.y1 + row * self.cell_size_y
        x2 = x1 + self.cell_size_x
        y2 = y1 + self.cell_size_y
        self.__cells[row][column].draw(x1, y1, x2, y2)
        self.__animate()

    def __draw_cells(self):
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                self.__draw_cell(row, col)

    def __reset_cells_visited(self):
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                self.__cells[row][col].visited = False

    def __animate(self):
        if self.__win is None:
            return
        self.__win.redraw()
        time.sleep(0.03)

    def __break_entrance_and_exit(self):
        # Remove top left top wall
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        self.__cells[-1][-1].has_bottom_wall = False
        self.__draw_cell(self.num_rows - 1, self.num_cols - 1)

    def __break_walls_r(self, row: int, col: int):
        # Mark current cell as visited
        self.__cells[row][col].visited = True
        while True:
            to_visit = []
            directions = [
                (row - 1, col, "has_top_wall", "has_bottom_wall"),  # up
                (row + 1, col, "has_bottom_wall", "has_top_wall"),  # down
                (row, col - 1, "has_left_wall", "has_right_wall"),  # left
                (row, col + 1, "has_right_wall", "has_left_wall"),  # right
            ]
            for next_row, next_col, wall, opp_wall in directions:
                # Check bounds and if visited
                if (
                    0 <= next_row < self.num_rows
                    and 0 <= next_col < self.num_cols
                    and not self.__cells[next_row][next_col].visited
                ):
                    to_visit.append((next_row, next_col, wall, opp_wall))
            if not to_visit:
                self.__draw_cell(row, col)
                return
            # Pick random cell
            next_row, next_col, wall, opp_wall = random.choice(to_visit)

            # Break walls between cells
            setattr(self.__cells[row][col], wall, False)
            self.__draw_cell(row, col)

            setattr(self.__cells[next_row][next_col], opp_wall, False)
            self.__draw_cell(next_row, next_col)

            self.__break_walls_r(next_row, next_col)

    def __solve_r(self, row: int, col: int):
        # Return true if the current cell is an end cell OR leads to the end cell. Return false if the current cell is a loser cell.
        self.__animate()
        self.__cells[row][col].visited = True
        if row == self.num_rows - 1 and col == self.num_cols - 1:
            return True

        directions = [
            (row - 1, col, "has_top_wall"),  # up
            (row + 1, col, "has_bottom_wall"),  # down
            (row, col - 1, "has_left_wall"),  # left
            (row, col + 1, "has_right_wall"),  # right
        ]
        for next_row, next_col, wall in directions:
            if (
                0 <= next_row < self.num_rows
                and 0 <= next_col < self.num_cols
                and not self.__cells[next_row][next_col].visited  # Not visited
                and not getattr(self.__cells[row][col], wall)  # No wall
            ):
                # Draw move between current cell and next cell
                self.__cells[row][col].draw_move(self.__cells[next_row][next_col])
                res = self.__solve_r(next_row, next_col)
                if res:
                    return True
                else:
                    self.__cells[row][col].draw_move(
                        self.__cells[next_row][next_col], undo=True
                    )
                    # Draw an undo move
        return False  # None of the directions worked

    def solve(self):
        return self.__solve_r(0, 0)
