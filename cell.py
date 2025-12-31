from __future__ import annotations
from graphics import Line, Point, Window


class Cell:
    def __init__(self, window: Window | None = None) -> None:
        self.__win = window
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.__x1 = -1
        self.__x2 = -1
        self.__y1 = -1
        self.__y2 = -1
        self.visited = False
        
        # Theme Colors
        self.WALL_COLOR = "#00f2ff"  # Neon Cyan
        self.BG_COLOR = "#1e1e1e"    # Dark Grey (matches canvas)
        self.MOVE_COLOR = "#ff0055"  # Neon Red/Pink
        self.UNDO_COLOR = "#444444"  # Grey

    def draw(self, x1, y1, x2, y2):
        self.__x1 = x1
        self.__y1 = y1
        self.__x2 = x2
        self.__y2 = y2

        if self.__win is None:
            return

        # Draw Left Wall
        line = Line(Point(x1, y1), Point(x1, y2))
        color = self.WALL_COLOR if self.has_left_wall else self.BG_COLOR
        self.__win.draw_line(line, color, width=2)

        # Draw Right Wall
        line = Line(Point(x2, y1), Point(x2, y2))
        color = self.WALL_COLOR if self.has_right_wall else self.BG_COLOR
        self.__win.draw_line(line, color, width=2)

        # Draw Top Wall
        line = Line(Point(x1, y1), Point(x2, y1))
        color = self.WALL_COLOR if self.has_top_wall else self.BG_COLOR
        self.__win.draw_line(line, color, width=2)

        # Draw Bottom Wall
        line = Line(Point(x1, y2), Point(x2, y2))
        color = self.WALL_COLOR if self.has_bottom_wall else self.BG_COLOR
        self.__win.draw_line(line, color, width=2)

    def draw_move(self, to_cell: Cell, undo=False):
        point1 = Point((self.__x1 + self.__x2) // 2, (self.__y1 + self.__y2) // 2)
        point2 = Point(
            (to_cell.__x1 + to_cell.__x2) // 2, (to_cell.__y1 + to_cell.__y2) // 2
        )
        if self.__win is None:
            return
        
        color = self.UNDO_COLOR if undo else self.MOVE_COLOR
        # Thicker line for the path
        self.__win.draw_line(Line(point1, point2), color, width=4)
