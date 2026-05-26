import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from tictactoe.board import Board
from tictactoe.player import ComputerPlayer

class TestTicTacToe(unittest.TestCase):
    def setUp(self) -> None:
        self.board = Board()

    def test_board_initialization(self) -> None:
        self.assertEqual(len(self.board.grid), 9)
        self.assertTrue(all(cell == " " for cell in self.board.grid))

    def test_valid_move(self) -> None:
        self.assertTrue(self.board.is_valid_move(0))
        self.board.make_move(0, "X")
        self.assertFalse(self.board.is_valid_move(0))
        self.assertEqual(self.board.grid[0], "X")

    def test_horizontal_winner(self) -> None:
        self.board.make_move(0, "X")
        self.board.make_move(1, "X")
        self.board.make_move(2, "X")
        self.assertEqual(self.board.check_winner(), "X")

    def test_vertical_winner(self) -> None:
        self.board.make_move(0, "O")
        self.board.make_move(3, "O")
        self.board.make_move(6, "O")
        self.assertEqual(self.board.check_winner(), "O")

    def test_diagonal_winner(self) -> None:
        self.board.make_move(2, "X")
        self.board.make_move(4, "X")
        self.board.make_move(6, "X")
        self.assertEqual(self.board.check_winner(), "X")

    def test_draw_condition(self) -> None:
        # Fill board in a draw configuration
        # X O X
        # X O O
        # O X X
        moves = [
            (0, "X"), (1, "O"), (2, "X"),
            (3, "X"), (4, "O"), (5, "O"),
            (6, "O"), (7, "X"), (8, "X")
        ]
        for pos, symbol in moves:
            self.board.make_move(pos, symbol)
        
        self.assertTrue(self.board.is_full())
        self.assertIsNone(self.board.check_winner())

    def test_ai_winning_move(self) -> None:
        # AI (symbol O) is one move away from winning
        # O O _
        # X X _
        # _ _ _
        self.board.make_move(0, "O")
        self.board.make_move(1, "O")
        self.board.make_move(3, "X")
        self.board.make_move(4, "X")
        
        ai = ComputerPlayer("AI", "O")
        best_move = ai.get_move(self.board)
        self.assertEqual(best_move, 2)  # AI should block/win at position 2

    def test_ai_blocking_move(self) -> None:
        # Opponent (symbol X) is one move away from winning, AI (symbol O) should block
        # X X _
        # _ _ _
        # _ _ _
        self.board.make_move(0, "X")
        self.board.make_move(1, "X")
        
        ai = ComputerPlayer("AI", "O")
        best_move = ai.get_move(self.board)
        self.assertEqual(best_move, 2)  # AI should block opponent at position 2

if __name__ == "__main__":
    unittest.main()
