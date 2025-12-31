from graphics import Window
from maze import Maze
import sys

# Global state
current_maze = None
win = None
update_time_label = None
update_steps_label = None

# Configuration
config = {
    "rows": 10,
    "cols": 12,
    "speed_val": 0,
    "gen_algo": "DFS",
    "solve_algo": "DFS"
}

def main():
    global win, current_maze, update_time_label, update_steps_label
    
    # Setup window
    screen_x = 1000  # Wider for sidebar
    screen_y = 600
    win = Window(screen_x - 300, screen_y) # Width passed to canvas is minus sidebar

    # UI Callbacks
    def on_generate():
        global current_maze
        # Reset labels
        if update_time_label: update_time_label("Time: 0.00s")
        if update_steps_label: update_steps_label("Steps: 0")

        # Re-calculate dimensions based on config
        margin = 50
        num_rows = config["rows"]
        num_cols = config["cols"]
        
        # Canvas dimensions
        canvas_w = 700 # Approx 1000 - 300
        canvas_h = 600
        
        cell_size_x = (canvas_w - 2 * margin) // num_cols
        cell_size_y = (canvas_h - 2 * margin) // num_rows
        
        # Smart speed adjustment
        if num_rows * num_cols > 400:
             # Set to Turbo (4) for large mazes
             config["speed_val"] = 4
        
        win.clear()
        
        current_maze = Maze(
            margin, margin, 
            num_rows, num_cols, 
            cell_size_x, cell_size_y, 
            win
        )
        
        # Apply current speed config
        apply_speed(config.get("speed_val", 0))
        current_maze.generate(config["gen_algo"])

    def on_solve():
        if current_maze:
            metrics = current_maze.solve(config["solve_algo"])
            if metrics["success"]:
                update_time_label(f"Time: {metrics['time']:.4f}s")
                update_steps_label(f"Steps: {metrics['steps']}")
            else:
                update_time_label("Failed")

    def on_clear_path():
        if current_maze:
            current_maze.clear_solution()
            if update_time_label: update_time_label("Time: 0.00s")
            if update_steps_label: update_steps_label("Steps: 0")

    def on_reset_grid():
        if current_maze:
            current_maze.reset_maze() # Full reset to grid
            if update_time_label: update_time_label("Time: 0.00s")
            if update_steps_label: update_steps_label("Steps: 0")

    def apply_speed(val):
        # Map -5 to 5 to (delay, steps)
        # 0 is default (0.01s, 1 step)
        
        mapping = {
            -5: (0.5, 1),
            -4: (0.2, 1),
            -3: (0.1, 1),
            -2: (0.05, 1),
            -1: (0.02, 1),
            0:  (0.01, 1),
            1:  (0.0, 1),
            2:  (0.0, 2),
            3:  (0.0, 5),
            4:  (0.0, 20),
            5:  (0.0, 100),
        }
        
        delay, steps = mapping.get(val, (0.01, 1))
        
        if current_maze:
            current_maze.set_speed(delay, steps)

    def on_speed_change(val):
        speed_val = int(val)
        config["speed_val"] = speed_val
        apply_speed(speed_val)

    def on_size_change(val):
        size = int(val)
        config["rows"] = size
        config["cols"] = int(size * 1.2) # Keep aspect ratio
    
    def on_gen_algo_change(val):
        config["gen_algo"] = val

    def on_solve_algo_change(val):
        config["solve_algo"] = val

    # Build Control Panel
    win.add_slider("Grid Size", 5, 100, 10, on_size_change)
    win.add_slider("Speed", -5, 5, 0, on_speed_change) 
    
    win.add_selector("Gen Algorithm", ["DFS", "Prims", "HuntAndKill"], "DFS", on_gen_algo_change)
    win.add_selector("Solve Algorithm", ["DFS", "BFS", "A*"], "DFS", on_solve_algo_change)

    win.add_button("Generate Maze", on_generate)
    win.add_button("Solve Maze", on_solve)
    win.add_button("Clear Path", on_clear_path)
    win.add_button("Reset to Grid", on_reset_grid)

    # Performance Metrics Section
    update_time_label = win.add_label("Time: 0.00s", font_size=12)
    update_steps_label = win.add_label("Steps: 0", font_size=12)

    # Initial Generate
    on_generate()

    win.wait_for_close()

if __name__ == "__main__":
    main()