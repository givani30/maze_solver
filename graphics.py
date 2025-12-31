from typing import Callable, NamedTuple, Any
from tkinter import Canvas, Tk, BOTH, Frame, Button, Scale, Label, StringVar, OptionMenu, HORIZONTAL, LEFT, RIGHT, TOP, X


class Point(NamedTuple):
    x: int
    y: int


class Line(NamedTuple):
    point_1: Point
    point_2: Point

    def draw(self, canvas: Canvas, fill_color: str, width: int = 2):
        canvas.create_line(
            self.point_1.x,
            self.point_1.y,
            self.point_2.x,
            self.point_2.y,
            fill=fill_color,
            width=width,
        )


class Window:
    def __init__(self, width: int, height: int, title="Maze Solver") -> None:
        self.__root = Tk()
        self.__root.title(title)
        self.__root.protocol("WM_DELETE_WINDOW", self.close)
        self.__root.geometry(f"{width + 300}x{height}")  # Add space for sidebar
        self.__root.configure(bg="#2d2d2d")

        # Main Layout
        self.main_container = Frame(self.__root, bg="#2d2d2d")
        self.main_container.pack(fill=BOTH, expand=True)

        # Control Panel (Sidebar)
        self.sidebar = Frame(self.main_container, width=300, bg="#2d2d2d", padx=10, pady=10)
        self.sidebar.pack(side=RIGHT, fill="y")
        self.sidebar.pack_propagate(False)

        # Canvas Area
        self.canvas_frame = Frame(self.main_container, bg="#2d2d2d")
        self.canvas_frame.pack(side=LEFT, fill=BOTH, expand=True)
        
        self.canvas = Canvas(
            master=self.canvas_frame, 
            width=width, 
            height=height, 
            bg="#1e1e1e", 
            highlightthickness=0
        )
        self.canvas.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        self.running = False

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def wait_for_close(self):
        self.running = True
        while self.running:
            self.redraw()

    def close(self):
        self.running = False
        try:
            self.__root.destroy()
        except:
            pass

    def draw_line(self, line: Line, fill_color="white", width=2):
        line.draw(self.canvas, fill_color, width)

    def clear(self):
        self.canvas.delete("all")

    # UI Widget Helpers
    def add_button(self, text: str, command: Callable[[], Any]):
        btn = Button(
            self.sidebar, 
            text=text, 
            command=command,
            bg="#4a4a4a",
            fg="white",
            activebackground="#666666",
            activeforeground="white",
            font=("Helvetica", 10, "bold"),
            bd=0,
            padx=10,
            pady=5
        )
        btn.pack(fill=X, pady=5)

    def add_label(self, text: str, font_size: int = 9) -> Callable[[str], None]:
        lbl = Label(self.sidebar, text=text, bg="#2d2d2d", fg="white", font=("Helvetica", font_size))
        lbl.pack(anchor="w", pady=(5, 0))
        
        def update_text(new_text: str):
            lbl.config(text=new_text)
            
        return update_text

    def add_slider(self, label: str, from_: int, to: int, initial: int, command: Callable[[str], Any]):
        lbl = Label(self.sidebar, text=label, bg="#2d2d2d", fg="white", font=("Helvetica", 9))
        lbl.pack(anchor="w", pady=(10, 0))
        
        slider = Scale(
            self.sidebar, 
            from_=from_, 
            to=to, 
            orient=HORIZONTAL, 
            command=command,
            bg="#2d2d2d",
            fg="white",
            troughcolor="#404040",
            highlightthickness=0,
            bd=0
        )
        slider.set(initial)
        slider.pack(fill=X)

    def add_selector(self, label: str, options: list[str], initial: str, command: Callable[[str], Any]):
        lbl = Label(self.sidebar, text=label, bg="#2d2d2d", fg="white", font=("Helvetica", 9))
        lbl.pack(anchor="w", pady=(10, 0))

        container = Frame(self.sidebar, bg="#2d2d2d")
        container.pack(fill=X, pady=5)

        # State
        current_idx = options.index(initial) if initial in options else 0
        value_label = Label(container, text=options[current_idx], bg="#4a4a4a", fg="white", width=10)
        
        def update_label():
            value_label.config(text=options[current_idx])
            command(options[current_idx])

        def prev():
            nonlocal current_idx
            current_idx = (current_idx - 1) % len(options)
            update_label()

        def next_():
            nonlocal current_idx
            current_idx = (current_idx + 1) % len(options)
            update_label()

        btn_prev = Button(container, text="<", command=prev, bg="#4a4a4a", fg="white", bd=0, padx=5)
        btn_prev.pack(side=LEFT)

        value_label.pack(side=LEFT, fill=X, expand=True, padx=5)

        btn_next = Button(container, text=">", command=next_, bg="#4a4a4a", fg="white", bd=0, padx=5)
        btn_next.pack(side=RIGHT)

