from graphics import Line, Point, Window
from cell import Cell
from maze import Maze


def main():
    # Setup window
    screen_x = 800
    screen_y = 600
    win = Window(screen_x, screen_y)

    # Maze parameters
    margin = 50
    num_rows = 10
    num_cols = 12
    # Calculate cell sizes to fit nicely
    cell_size_x = (screen_x - 2 * margin) // num_cols
    cell_size_y = (screen_y - 2 * margin) // num_rows

    # Initialize Maze
    maze = Maze(margin, margin, num_rows, num_cols, cell_size_x, cell_size_y, win)

    # Solve maze
    maze.solve()
    win.wait_for_close()


if __name__ == "__main__":
    main()
