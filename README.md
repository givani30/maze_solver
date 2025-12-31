# Maze Solver

A Python and Tkinter application for visualizing graph theory algorithms. This tool demonstrates procedural generation and pathfinding through a GUI, allowing users to compare the behavior and efficiency of different algorithms in real-time.

## Features

*   **Algorithm Visualization**: Real-time rendering of generation and solving steps.
*   **Generation Algorithms**:
    *   **DFS (Iterative)**: Stack-based backtracking. Creates deep, winding paths.
    *   **Prim's Algorithm**: Randomized Minimum Spanning Tree approach. High branching factor.
    *   **Hunt-and-Kill**: Hybrid random walk and scanning method.
*   **Pathfinding Solvers**:
    *   **DFS**: Unweighted, non-optimal pathfinding.
    *   **BFS**: Unweighted, shortest-path guarantee.
    *   **A* (A-Star)**: Weighted heuristic search (Manhattan distance).
*   **Metrics**: Tracks execution time and total steps visited.
*   **Configuration**: 
    *   Variable grid size (up to 100x100).
    *   Adjustable tick rate/animation speed.

## Installation

Built with the Python standard library. No external dependencies required.

```bash
git clone https://github.com/givani30/mazesolver.git
cd mazesolver
```

## Usage

Execute the entry point:

```bash
python3 main.py
```

### Controls
*   **Grid Size**: Sets grid dimensions.
*   **Speed**: Controls the animation delay and batching. Positive values batch multiple steps per frame for faster rendering.
*   **Algorithms**: Select generators and solvers via the sidebar.

## Project Structure

*   `main.py`: Application entry point and UI layout.
*   `maze.py`: Grid state management and algorithm dispatch.
*   `graphics.py`: Tkinter canvas wrappers and UI components.
*   `algorithms/`: Implementation of graph traversal logic.
    *   `generators.py`: Maze generation logic.
    *   `solvers.py`: Pathfinding logic.

## License

MIT License - see [LICENSE](LICENSE) for details.