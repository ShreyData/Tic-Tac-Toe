import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
def main() -> None:
    # 1. Check for --cli flag (default is Pygame GUI)
    use_cli = any(arg.lower() in ["--cli", "-cli"] for arg in sys.argv)

    # 2. Launch Pygame GUI by default
    if not use_cli:
        try:
            from tictactoe.pygame_gui import run_pygame_gui
            print("Launching Pygame neon GUI...")
            run_pygame_gui()
            return
        except Exception as e:
            print(f"\n\033[93mNotice: Could not load Pygame GUI (Error: {e}).\033[0m")
            print("\033[96mFalling back to CLI mode.\033[0m\n")

    # 3. CLI mode (explicit --cli flag or Pygame fallback)


    # 2. Run the interactive CLI version
    from tictactoe.player import HumanPlayer, ComputerPlayer
    from tictactoe.game import Game
    import os

    def clear_screen() -> None:
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header() -> None:
        cyan = "\033[36m"
        bold = "\033[1m"
        reset = "\033[0m"
        print(f"{cyan}{bold}=====================================")
        print("        CLASSIC TIC TAC TOE          ")
        print(f"====================================={reset}")

    def select_game_mode() -> int:
        while True:
            print_header()
            print("Select Game Mode:")
            print("1. Player vs Player (Local)")
            print("2. Player vs Computer (AI)")
            print("3. Exit")
            
            choice = input("\nEnter choice (1-3): ").strip()
            
            if choice in ['1', '2', '3']:
                return int(choice)
            
            clear_screen()
            print("\033[93mInvalid choice! Please select 1, 2, or 3.\033[0m\n")

    def run_pvp() -> None:
        clear_screen()
        print_header()
        print("--- Player vs Player Setup ---\n")
        
        p1_name = input("Enter Player 1 Name (Symbol: X): ").strip() or "Player 1"
        p2_name = input("Enter Player 2 Name (Symbol: O): ").strip() or "Player 2"
        
        p1 = HumanPlayer(p1_name, "X")
        p2 = HumanPlayer(p2_name, "O")
        
        while True:
            clear_screen()
            print_header()
            game = Game(p1, p2)
            game.play()
            
            play_again = input("Do you want to play again? (y/n): ").strip().lower()
            if play_again != 'y':
                break

    def run_pvc() -> None:
        clear_screen()
        print_header()
        print("--- Player vs Computer Setup ---\n")
        
        human_name = input("Enter your name: ").strip() or "Human"
        
        while True:
            print("\nWho should go first?")
            print("1. You (Symbol: X)")
            print("2. Computer (Symbol: X)")
            order = input("Select order (1-2): ").strip()
            if order in ['1', '2']:
                break
            print("\033[93mInvalid selection. Choose 1 or 2.\033[0m")
            
        if order == '1':
            p1 = HumanPlayer(human_name, "X")
            p2 = ComputerPlayer("NeuralNet AI", "O")
        else:
            p1 = ComputerPlayer("NeuralNet AI", "X")
            p2 = HumanPlayer(human_name, "O")

        while True:
            clear_screen()
            print_header()
            game = Game(p1, p2)
            game.play()
            
            play_again = input("Do you want to play again? (y/n): ").strip().lower()
            if play_again != 'y':
                break

    clear_screen()
    while True:
        mode = select_game_mode()
        
        if mode == 1:
            run_pvp()
        elif mode == 2:
            run_pvc()
        elif mode == 3:
            clear_screen()
            print("\nThanks for playing Tic Tac Toe! Goodbye! 👋\n")
            break
            
        clear_screen()

if __name__ == "__main__":
    main()
