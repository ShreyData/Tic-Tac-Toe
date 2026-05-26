import random
from abc import ABC, abstractmethod
from tictactoe.board import Board

class Player(ABC):
    """Abstract base class representing a player in Tic Tac Toe."""
    
    def __init__(self, name: str, symbol: str) -> None:
        self.name = name
        self.symbol = symbol

    @abstractmethod
    def get_move(self, board: Board) -> int:
        """Determines the player's move. Should return an index between 0 and 8."""
        pass


class HumanPlayer(Player):
    """A human-controlled player that makes moves via keyboard input."""
    
    def get_move(self, board: Board) -> int:
        while True:
            try:
                user_input = input(f"{self.name} ({self.symbol}), enter your move (1-9): ").strip()
                position = int(user_input) - 1
                
                if board.is_valid_move(position):
                    return position
                else:
                    print("\033[93mInvalid move. That position is either taken or out of range. Try again!\033[0m")
            except ValueError:
                print("\033[93mPlease enter a valid number between 1 and 9.\033[0m")


class ComputerPlayer(Player):
    """An AI-controlled player that uses Minimax for optimal decision-making."""
    
    def get_move(self, board: Board) -> int:
        print(f"{self.name} is thinking...")
        
        # If it's the computer's first move and board is empty, pick the center or a corner for speed
        available_moves = board.get_available_moves()
        if len(available_moves) == 9:
            return 4  # Center position
            
        best_score = float('-inf')
        best_move = None
        
        # We need to determine the opponent's symbol
        opponent_symbol = 'O' if self.symbol == 'X' else 'X'
        
        for move in available_moves:
            # Make temporary move
            board.grid[move] = self.symbol
            # Evaluate move using minimax
            score = self._minimax(board, 0, False, self.symbol, opponent_symbol)
            # Undo move
            board.grid[move] = " "
            
            if score > best_score:
                best_score = score
                best_move = move
                
        return best_move if best_move is not None else random.choice(available_moves)

    def _minimax(self, board: Board, depth: int, is_maximizing: bool, ai_symbol: str, opponent_symbol: str) -> int:
        """Minimax algorithm to find the optimal score for a board state."""
        winner = board.check_winner()
        if winner == ai_symbol:
            return 10 - depth
        elif winner == opponent_symbol:
            return depth - 10
        elif board.is_full():
            return 0

        if is_maximizing:
            best_score = float('-inf')
            for move in board.get_available_moves():
                board.grid[move] = ai_symbol
                score = self._minimax(board, depth + 1, False, ai_symbol, opponent_symbol)
                board.grid[move] = " "
                best_score = max(score, best_score)
            return int(best_score)
        else:
            best_score = float('inf')
            for move in board.get_available_moves():
                board.grid[move] = opponent_symbol
                score = self._minimax(board, depth + 1, True, ai_symbol, opponent_symbol)
                board.grid[move] = " "
                best_score = min(score, best_score)
            return int(best_score)
