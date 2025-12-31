import time
import random
import math
import heapq
from typing import List, Tuple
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
        self.__cells: List[List[Cell]] = []
        self.animation_delay = 0.01  # Default speed
        self.steps_per_frame = 1
        self.step_count = 0
        
        if seed is not None:
            random.seed(seed)

        self.__create_cells()

    def __create_cells(self):
        self.__cells = [
            [Cell(self.__win) for _ in range(self.num_cols)] 
            for _ in range(self.num_rows)
        ]
        self.__draw_cells(animate=False)

    def __draw_cell(self, row: int, column: int, animate=True):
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
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                self.__draw_cell(row, col, animate=animate)

    def set_speed(self, delay: float, steps_per_frame: int = 1):
        self.animation_delay = delay
        self.steps_per_frame = max(1, steps_per_frame)

    # Legacy support if needed, or just remove
    def set_animation_speed(self, delay: float):
        self.set_speed(delay, 1)

    def __animate(self):
        if self.__win is None:
            return
        
        self.step_count += 1
        if self.step_count % self.steps_per_frame == 0:
            self.__win.redraw()
            if self.animation_delay > 0:
                time.sleep(self.animation_delay)

    def reset_maze(self):
        """Resets walls and visited status for all cells."""
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                cell = self.__cells[row][col]
                cell.has_left_wall = True
                cell.has_right_wall = True
                cell.has_top_wall = True
                cell.has_bottom_wall = True
                cell.visited = False
        
        # Clear canvas and redraw instantly
        if self.__win:
            self.__win.clear()
        self.__draw_cells(animate=False)

    def reset_visited(self):
        """Resets only the visited status (for re-solving)."""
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
        self.reset_maze()
        
        if algorithm == "DFS":
            self.__break_walls_r(0, 0)
        elif algorithm == "Prims":
            self.__generate_prims()
        elif algorithm == "HuntAndKill":
            self.__generate_hunt_and_kill()
            
        self.__break_entrance_and_exit()
        self.reset_visited()

    def solve(self, algorithm="DFS"):
        self.reset_visited()
        start_time = time.time()
        result = False
        steps = 0
        
        if algorithm == "DFS":
            result, steps = self.__solve_dfs(0, 0)
        elif algorithm == "BFS":
            result, steps = self.__solve_bfs()
        elif algorithm == "A*":
            result, steps = self.__solve_astar()
        
        end_time = time.time()
        duration = end_time - start_time
        
        return {
            "success": result,
            "time": duration,
            "steps": steps
        }

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        self.__cells[self.num_rows - 1][self.num_cols - 1].has_bottom_wall = False
        self.__draw_cell(self.num_rows - 1, self.num_cols - 1)

    # --- Generation Algorithms ---

    def __break_walls_r(self, row: int, col: int):
        self.__cells[row][col].visited = True
        while True:
            to_visit = []
            directions = [
                (row - 1, col, "has_top_wall", "has_bottom_wall"),
                (row + 1, col, "has_bottom_wall", "has_top_wall"),
                (row, col - 1, "has_left_wall", "has_right_wall"),
                (row, col + 1, "has_right_wall", "has_left_wall"),
            ]
            for next_row, next_col, wall, opp_wall in directions:
                if (
                    0 <= next_row < self.num_rows
                    and 0 <= next_col < self.num_cols
                    and not self.__cells[next_row][next_col].visited
                ):
                    to_visit.append((next_row, next_col, wall, opp_wall))
            
            if not to_visit:
                self.__draw_cell(row, col)
                return

            next_row, next_col, wall, opp_wall = random.choice(to_visit)

            setattr(self.__cells[row][col], wall, False)
            self.__draw_cell(row, col)
            setattr(self.__cells[next_row][next_col], opp_wall, False)
            self.__draw_cell(next_row, next_col)

            self.__break_walls_r(next_row, next_col)

    def __generate_prims(self):
        start_row, start_col = random.randint(0, self.num_rows-1), random.randint(0, self.num_cols-1)
        self.__cells[start_row][start_col].visited = True
        
        walls = []
        self.__add_walls_to_list(start_row, start_col, walls)

        while walls:
            wall_info = random.choice(walls)
            walls.remove(wall_info)
            r, c, direction = wall_info
            
            dr, dc, wall_attr, opp_wall_attr = 0, 0, "", ""
            if direction == "top":
                dr, dc, wall_attr, opp_wall_attr = -1, 0, "has_top_wall", "has_bottom_wall"
            elif direction == "bottom":
                dr, dc, wall_attr, opp_wall_attr = 1, 0, "has_bottom_wall", "has_top_wall"
            elif direction == "left":
                dr, dc, wall_attr, opp_wall_attr = 0, -1, "has_left_wall", "has_right_wall"
            elif direction == "right":
                dr, dc, wall_attr, opp_wall_attr = 0, 1, "has_right_wall", "has_left_wall"

            nr, nc = r + dr, c + dc
            if 0 <= nr < self.num_rows and 0 <= nc < self.num_cols:
                if not self.__cells[nr][nc].visited:
                    setattr(self.__cells[r][c], wall_attr, False)
                    setattr(self.__cells[nr][nc], opp_wall_attr, False)
                    
                    self.__cells[nr][nc].visited = True
                    self.__draw_cell(r, c)
                    self.__draw_cell(nr, nc)
                    self.__add_walls_to_list(nr, nc, walls)

    def __add_walls_to_list(self, r, c, walls):
        if r > 0: walls.append((r, c, "top"))
        if r < self.num_rows - 1: walls.append((r, c, "bottom"))
        if c > 0: walls.append((r, c, "left"))
        if c < self.num_cols - 1: walls.append((r, c, "right"))

    def __generate_hunt_and_kill(self):
        # Start at random position
        curr = (random.randint(0, self.num_rows-1), random.randint(0, self.num_cols-1))
        
        while curr:
            r, c = curr
            self.__cells[r][c].visited = True
            
            # Kill phase: Random walk
            unvisited_neighbors = []
            directions = [
                (r - 1, c, "has_top_wall", "has_bottom_wall"),
                (r + 1, c, "has_bottom_wall", "has_top_wall"),
                (r, c - 1, "has_left_wall", "has_right_wall"),
                (r, c + 1, "has_right_wall", "has_left_wall"),
            ]
            for nr, nc, wall, opp_wall in directions:
                if 0 <= nr < self.num_rows and 0 <= nc < self.num_cols and not self.__cells[nr][nc].visited:
                    unvisited_neighbors.append((nr, nc, wall, opp_wall))
            
            if unvisited_neighbors:
                nr, nc, wall, opp_wall = random.choice(unvisited_neighbors)
                setattr(self.__cells[r][c], wall, False)
                setattr(self.__cells[nr][nc], opp_wall, False)
                self.__draw_cell(r, c)
                self.__draw_cell(nr, nc)
                curr = (nr, nc)
            else:
                # Hunt phase: Scan for unvisited cell adjacent to visited cell
                curr = None
                for hr in range(self.num_rows):
                    for hc in range(self.num_cols):
                        if not self.__cells[hr][hc].visited:
                            # Check neighbors for a visited one
                            visited_neighbors = []
                            h_directions = [
                                (hr - 1, hc, "has_top_wall", "has_bottom_wall"),
                                (hr + 1, hc, "has_bottom_wall", "has_top_wall"),
                                (hr, hc - 1, "has_left_wall", "has_right_wall"),
                                (hr, hc + 1, "has_right_wall", "has_left_wall"),
                            ]
                            for hnr, hnc, hwall, hopp_wall in h_directions:
                                if 0 <= hnr < self.num_rows and 0 <= hnc < self.num_cols and self.__cells[hnr][hnc].visited:
                                    visited_neighbors.append((hnr, hnc, hwall, hopp_wall))
                            
                            if visited_neighbors:
                                # Found a valid target to restart walk
                                hnr, hnc, hwall, hopp_wall = random.choice(visited_neighbors)
                                setattr(self.__cells[hr][hc], hwall, False)
                                setattr(self.__cells[hnr][hnc], hopp_wall, False)
                                self.__draw_cell(hr, hc)
                                self.__draw_cell(hnr, hnc)
                                curr = (hr, hc)
                                break
                    if curr:
                        break

    # --- Solving Algorithms ---

    def __solve_dfs(self, row: int, col: int, steps=0) -> Tuple[bool, int]:
        self.__animate()
        self.__cells[row][col].visited = True
        steps += 1
        
        if row == self.num_rows - 1 and col == self.num_cols - 1:
            return True, steps

        directions = [
            (row - 1, col, "has_top_wall"),
            (row + 1, col, "has_bottom_wall"),
            (row, col - 1, "has_left_wall"),
            (row, col + 1, "has_right_wall"),
        ]
        for next_row, next_col, wall in directions:
            if (
                0 <= next_row < self.num_rows
                and 0 <= next_col < self.num_cols
                and not self.__cells[next_row][next_col].visited
                and not getattr(self.__cells[row][col], wall)
            ):
                self.__cells[row][col].draw_move(self.__cells[next_row][next_col])
                result, steps = self.__solve_dfs(next_row, next_col, steps)
                if result:
                    return True, steps
                else:
                    self.__cells[row][col].draw_move(
                        self.__cells[next_row][next_col], undo=True
                    )
        return False, steps

    def __solve_bfs(self) -> Tuple[bool, int]:
        queue = [(0, 0)]
        came_from = {}
        self.__cells[0][0].visited = True
        steps = 0
        
        found = False
        while queue:
            self.__animate()
            r, c = queue.pop(0)
            steps += 1
            
            if r == self.num_rows - 1 and c == self.num_cols - 1:
                found = True
                break

            directions = [
                (r - 1, c, "has_top_wall"),
                (r + 1, c, "has_bottom_wall"),
                (r, c - 1, "has_left_wall"),
                (r, c + 1, "has_right_wall"),
            ]
            
            for nr, nc, wall in directions:
                if (
                    0 <= nr < self.num_rows
                    and 0 <= nc < self.num_cols
                    and not self.__cells[nr][nc].visited
                    and not getattr(self.__cells[r][c], wall)
                ):
                    self.__cells[nr][nc].visited = True
                    came_from[(nr, nc)] = (r, c)
                    queue.append((nr, nc))
                    self.__cells[r][c].draw_move(self.__cells[nr][nc], undo=True)
                    self.__animate()
        
        if found:
            self.__reconstruct_path(came_from, (self.num_rows - 1, self.num_cols - 1))
            return True, steps
            
        return False, steps

    def __solve_astar(self) -> Tuple[bool, int]:
        # Priority Queue: (f_score, row, col)
        start = (0, 0)
        end = (self.num_rows - 1, self.num_cols - 1)
        
        open_set = []
        heapq.heappush(open_set, (0, start[0], start[1]))
        
        came_from = {}
        
        # g_score: cost from start to current
        g_score = {start: 0}
        
        # f_score: g_score + heuristic (Manhattan)
        f_score = {start: self.__heuristic(start, end)}
        
        open_set_hash = {start} # For faster lookup
        steps = 0

        while open_set:
            self.__animate()
            current = heapq.heappop(open_set)
            r, c = current[1], current[2]
            curr_node = (r, c)
            open_set_hash.discard(curr_node)

            if not self.__cells[r][c].visited:
                 self.__cells[r][c].visited = True
                 steps += 1

            if curr_node == end:
                self.__reconstruct_path(came_from, end)
                return True, steps

            directions = [
                (r - 1, c, "has_top_wall"),
                (r + 1, c, "has_bottom_wall"),
                (r, c - 1, "has_left_wall"),
                (r, c + 1, "has_right_wall"),
            ]

            for nr, nc, wall in directions:
                neighbor = (nr, nc)
                if (
                    0 <= nr < self.num_rows
                    and 0 <= nc < self.num_cols
                    and not getattr(self.__cells[r][c], wall)
                ):
                    tentative_g_score = g_score[curr_node] + 1
                    
                    if tentative_g_score < g_score.get(neighbor, float('inf')):
                        came_from[neighbor] = curr_node
                        g_score[neighbor] = tentative_g_score
                        f_score[neighbor] = tentative_g_score + self.__heuristic(neighbor, end)
                        
                        if neighbor not in open_set_hash:
                            heapq.heappush(open_set, (f_score[neighbor], nr, nc))
                            open_set_hash.add(neighbor)
                            # Visualize consideration
                            self.__cells[r][c].draw_move(self.__cells[nr][nc], undo=True)
        
        return False, steps

    def __heuristic(self, p1, p2):
        # Manhattan distance
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    def __reconstruct_path(self, came_from, current):
        path = []
        while current in came_from:
            path.append(current)
            current = came_from[current]
        path.append((0, 0)) # Start
        path.reverse()
        
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i+1]
            self.__cells[r1][c1].draw_move(self.__cells[r2][c2])
            self.__animate()
