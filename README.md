# Classic Tic Tac Toe (Python Modular Class Implementation)

A clean, modular, and terminal/GUI-friendly implementation of the classic Tic Tac Toe game written in Python. It includes a smart AI opponent powered by the Minimax algorithm and supports both an interactive terminal mode and a sleek, modern desktop GUI.

## Project Structure

```
Project_2/
│
├── tictactoe/               # Core game engine module
│   ├── __init__.py          # Marks the folder as a package
│   ├── board.py             # Board state, display, and win checks
│   ├── player.py            # Player base class, HumanPlayer, and ComputerPlayer (Minimax AI)
│   ├── game.py              # Game controller loop and orchestration
│   └── gui.py               # Modern Tkinter desktop GUI
│
├── tests/                   # Automated unit tests
│   └── test_tictactoe.py    # Test suite for game rules, minimax decisions, etc.
│
├── main.py                  # CLI & GUI unified launcher
└── README.md                # Project documentation
```

## Features

- **Modular Design**: Fully decoupled entities using Python OOP practices and clean interfaces.
- **Two Visual Interfaces**:
  - **Sleek Desktop GUI (Default)**: Modern, responsive layout with dark mode aesthetics, interactive hover states, Neon Pink/Cyan indicators, and game score tracking.
  - **Dynamic CLI (Fallback)**: Built using colored terminal ANSI characters for headless servers or vintage game sessions.
- **Two Game Modes**:
  1. **Player vs Player (Local)**: Play against a friend locally.
  2. **Player vs Computer (AI)**: Play against an unbeatable computer opponent using the **Minimax AI** algorithm.
- **Automated Tests**: Unit tests verify board win/draw conditions and the AI's ability to block/win.

## How to Play

### 1. Run the Game

By default, launching `main.py` will load the graphical desktop application:

```bash
python3 main.py
```

To explicitly run the terminal version (bypassing the GUI check), use the `--cli` flag:

```bash
python3 main.py --cli
```

### 2. Run the Unit Tests

To run the automated tests, execute:

```bash
PYTHONPATH=. python3 tests/test_tictactoe.py
```
