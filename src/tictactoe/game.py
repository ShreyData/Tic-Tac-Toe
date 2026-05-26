from tictactoe.board import Board
from tictactoe.player import Player

class Game:
    """Manages the main game loop and orchestrates moves, board states, and turns."""
    
    def __init__(self, player1: Player, player2: Player) -> None:
        self.board = Board()
        self.player1 = player1
        self.player2 = player2
        self.current_player = player1

    def switch_player(self) -> None:
        """Alternates the turn between player 1 and player 2."""
        if self.current_player == self.player1:
            self.current_player = self.player2
        else:
            self.current_player = self.player1

    def play(self) -> str | None:
        """Runs the main game loop until there is a winner or a draw.
        Returns the winning symbol ('X' or 'O') or None if it's a draw.
        """
        print(f"\n\033[1mStarting game between {self.player1.name} ({self.player1.symbol}) and {self.player2.name} ({self.player2.symbol})!\033[0m")
        self.board.display()

        while True:
            # 1. Ask current player for move
            move = self.current_player.get_move(self.board)
            
            # 2. Apply move
            self.board.make_move(move, self.current_player.symbol)
            
            # 3. Render updated board
            self.board.display()

            # 4. Check for winner
            winner_symbol = self.board.check_winner()
            if winner_symbol:
                winner_player = self.player1 if winner_symbol == self.player1.symbol else self.player2
                print(f"\033[1;92m🎉 Congratulations! {winner_player.name} ({winner_symbol}) wins! 🎉\033[0m\n")
                return winner_symbol

            # 5. Check for draw
            if self.board.is_full():
                print("\033[1;93m🤝 It's a draw! Well played both! 🤝\033[0m\n")
                return None

            # 6. Switch turns
            self.switch_player()
