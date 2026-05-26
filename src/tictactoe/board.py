class Board:
    """Represents the Tic Tac Toe board and handles board state, validation, and rendering."""
    
    def __init__(self) -> None:
        self.grid = [" " for _ in range(9)]  # 9 cells, 0-indexed

    def display(self) -> None:
        """Displays the board in a clean, readable terminal format."""
        # Using ANSI escape codes for subtle color highlighting of the board structure
        cyan = "\033[36m"
        reset = "\033[0m"
        bold = "\033[1m"
        
        # Color helper for symbols
        def colored_symbol(cell: str, index: int) -> str:
            if cell == "X":
                return f"\033[91m{bold}X{reset}"  # Bright Red X
            elif cell == "O":
                return f"\033[94m{bold}O{reset}"  # Bright Blue O
            else:
                return f"\033[90m{index + 1}{reset}"  # Muted grey cell number (1-9) for helper

        print("\n")
        print(f" {colored_symbol(self.grid[0], 0)} {cyan}|{reset} {colored_symbol(self.grid[1], 1)} {cyan}|{reset} {colored_symbol(self.grid[2], 2)} ")
        print(f"{cyan}---+---+---{reset}")
        print(f" {colored_symbol(self.grid[3], 3)} {cyan}|{reset} {colored_symbol(self.grid[4], 4)} {cyan}|{reset} {colored_symbol(self.grid[5], 5)} ")
        print(f"{cyan}---+---+---{reset}")
        print(f" {colored_symbol(self.grid[6], 6)} {cyan}|{reset} {colored_symbol(self.grid[7], 7)} {cyan}|{reset} {colored_symbol(self.grid[8], 8)} ")
        print("\n")

    def is_valid_move(self, position: int) -> bool:
        """Checks if a position (0 to 8) is empty and valid."""
        return 0 <= position < 9 and self.grid[position] == " "

    def make_move(self, position: int, symbol: str) -> bool:
        """Places a symbol at the given position if the move is valid."""
        if self.is_valid_move(position):
            self.grid[position] = symbol
            return True
        return False

    def get_available_moves(self) -> list[int]:
        """Returns a list of all currently empty positions (0-8)."""
        return [i for i, cell in enumerate(self.grid) if cell == " "]

    def check_winner(self) -> str | None:
        """Checks if there is a winner. Returns 'X', 'O', or None."""
        win_conditions = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
            (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
            (0, 4, 8), (2, 4, 6)              # Diagonals
        ]
        
        for pos1, pos2, pos3 in win_conditions:
            if self.grid[pos1] != " " and self.grid[pos1] == self.grid[pos2] == self.grid[pos3]:
                return self.grid[pos1]
        
        return None

    def is_full(self) -> bool:
        """Checks if the board is completely filled (draw condition)."""
        return " " not in self.grid

    def reset(self) -> None:
        """Resets the board state to empty."""
        self.grid = [" " for _ in range(9)]
