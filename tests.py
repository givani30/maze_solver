import unittest
from maze import Maze


class Tests(unittest.TestCase):
    def test_maze_create_cells(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        self.assertEqual(
            len(m1._Maze__cells),
            num_rows,
        )
        self.assertEqual(
            len(m1._Maze__cells[0]),
            num_cols,
        )

    def test_maze_break_entrance_and_exit(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        # We must explicitly generate to break entrance/exit now
        m1.generate("DFS") 
        self.assertEqual(
            m1._Maze__cells[0][0].has_top_wall,
            False,
        )
        self.assertEqual(
            m1._Maze__cells[num_rows - 1][num_cols - 1].has_bottom_wall,
            False,
        )

    def test_reset_maze(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        m1.generate("DFS")
        
        # Verify walls are broken somewhere
        m1.reset_maze()
        
        # Verify entrance is closed again
        self.assertEqual(
            m1._Maze__cells[0][0].has_top_wall,
            True,
        )
        # Verify visited status is reset
        self.assertEqual(
             m1._Maze__cells[0][0].visited,
             False
        )


if __name__ == "__main__":
    unittest.main()