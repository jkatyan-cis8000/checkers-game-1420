# Checkers Game Architecture

## Overview
This is an 8x8 Checkers (Draughts) game implementation with standard rules including:
- Turn-based gameplay for two players (Red and White)
- Piece movement with capture rules
- Kinging rules (promotion to king upon reaching the opposite end)
- Algebraic notation for move input

## Module Breakdown

### 1. Board Module (`board.py`)
**Responsibility**: Represent and manage the 8x8 checkers board state.

**Key Concepts**:
- Uses standard checkers numbering: squares numbered 1-32 (dark squares only)
- Pieces are stored as integers: 0 (empty), 1 (red), 2 (red king), 3 (white), 4 (white king)
- Board layout: Initial setup places pieces on rows 1-3 (white) and rows 6-8 (red)

**Public Interface**:
```python
class Board:
    def __init__(self)
    def reset_board() -> None              # Initialize standard starting position
    def get_piece(square: int) -> int      # Get piece at square (1-32)
    def set_piece(square: int, piece: int) -> None  # Place piece on square
    def clear_piece(square: int) -> None   # Remove piece from square
    def get_board_state() -> List[int]     # Return list of 32 pieces (index 0-31 for squares 1-32)
    def is_valid_square(square: int) -> bool       # Check if square is in valid range
    def copy() -> Board                    # Return a copy of the board
```

**Piece Constants**:
- `EMPTY = 0`
- `RED = 1`
- `RED_KING = 2`
- `WHITE = 3`
- `WHITE_KING = 4`

---

### 2. Move Parser & Validator Module (`move_validator.py`)
**Responsibility**: Parse and validate moves in algebraic notation.

**Key Concepts**:
- Move notation: "from-to" (e.g., "3-5", "7-14")
- Multi-jump notation: "7-14-21-29" (chain jumps in single turn)
- Must distinguish between regular moves and captures
- Regular pieces can only move forward diagonally; kings can move backward too

**Public Interface**:
```python
class Move:
    from_square: int       # Source square
    to_square: int         # Destination square
    captured_squares: List[int]  # Squares of captured pieces (empty for non-captures)
    is_capture: bool       # True if this move captures a piece
    is_king_move: bool     # True if king moved backward

class MoveValidator:
    def __init__(board: Board)
    def parse_move(move_string: str) -> Move  # Parse "3-5" or "7-14-21" notation
    def is_valid_move(move: Move, piece_type: int) -> bool  # Validate move legality
    def get_available_moves(square: int, piece_type: int) -> List[Move]  # All legal moves from square
    def get_all_captures(piece_type: int) -> List[Move]  # All capture moves available for piece_type
    def must_capture(piece_type: int) -> bool  # True if captures are forced
```

---

### 3. Game Engine Module (`game_engine.py`)
**Responsibility**: Manage game logic and state transitions.

**Key Concepts**:
- Alternates between Red and White players
- Applies moves to board, manages captures, handles kinging
- Enforces mandatory capture rule
- Detects game end conditions

**Public Interface**:
```python
class GameEngine:
    PLAYER_RED = 1
    PLAYER_WHITE = 2
    STATUS_ONGOING = "ongoing"
    STATUS_RED_WINS = "red_wins"
    STATUS_WHITE_WINS = "white_wins"
    
    def __init__(board: Board)
    def apply_move(move: Move, player: int) -> None  # Execute a move
    def make_king(square: int) -> None              # Promote piece to king
    def remove_captured_pieces(move: Move) -> None   # Remove captured pieces from board
    def get_current_player() -> int                 # Return PLAYER_RED or PLAYER_WHITE
    def switch_player() -> None                     # Alternate current player
    def get_legal_moves(player: int) -> List[Move]  # Get all legal moves for current player
    def is_game_over() -> bool                      # Check end conditions
    def get_status() -> str                         # Return game status (ongoing/red_wins/white_wins)
    def get_available_pieces_count(player: int) -> int  # Count pieces for a player
```

---

### 4. Display Module (`display.py`)
**Responsibility**: Render board and game state to the user.

**Public Interface**:
```python
def render_board(board: Board) -> str    # Return formatted board string (1-32 numbering)
def show_board(board: Board) -> None     # Print board to console
def show_game_status(engine: GameEngine) -> None  # Display whose turn and game status
def show_message(message: str) -> None   # Display a message
def show_move_result(move: Move, is_capture: bool, is_king: bool) -> None  # Display move info
```

---

### 5. Main Game Loop Module (`checkers_game.py`)
**Responsibility**: Coordinate all modules and manage game flow.

**Public Interface**:
```python
class CheckersGame:
    def __init__()                  # Initialize all components
    def reset_game() -> None        # Reset to initial state
    def play() -> None              # Main game loop
    def get_player_move() -> str    # Prompt and get move input
    def process_move(move_str: str) -> bool  # Validate and apply move, return success
    def handle_move_error(error: Exception) -> None  # Display error messages
    def check_game_end() -> bool    # Check if game is over
    def display_game_end() -> None  # Show final state and winner
```

---

## Data Flow

1. **Game Initialization**
   - Create Board in standard starting position
   - Create GameEngine with the board
   - Create MoveValidator with the board
   - Create CheckersGame to coordinate

2. **Turn Loop**
   - Display current board state
   - Display whose turn it is
   - Prompt for move input (e.g., "3-5")
   - MoveValidator parses the string into a Move object
   - MoveValidator checks move legality
   - GameEngine applies the move (updates board, removes captured pieces)
   - Check for kinging
   - Check for game end
   - Switch to next player

3. **Move Processing**
   - Regular Move: piece moves to adjacent diagonal square (forward only for non-kings)
   - Capture: piece jumps over opponent piece to landing square (both forward and backward)
   - Kinging: when a piece reaches the opposite end row
   - Multi-capture: if a piece can capture again, it must continue (or optionally can stop)

---

## Key Rules

### Board Setup
- 8x8 board, pieces only on dark squares (numbered 1-32)
- Red pieces start on squares 1-12 (top rows)
- White pieces start on squares 21-32 (bottom rows)

### Movement Rules
- **Regular Piece**: Moves one square diagonally forward only
- **King**: Moves one square diagonally in any direction (forward or backward)
- **Captures**: Jump over opponent piece to empty square beyond (removes captured piece)
- **Multi-capture**: If a piece can capture again after landing, it may continue (chain jumps)

### Kinging
- When a regular piece reaches the last row (row 8 for red, row 1 for white), it becomes a king
- Kings can move backward as well as forward

### Game End
- A player loses when they have no pieces left or no legal moves available

---

## Testing Strategy

- **Unit Tests**: Test individual modules (board, validator, engine) in isolation
- **Integration Tests**: Test complete game scenarios, move sequences, edge cases
- **Manual Testing**: Play full games to verify correctness

---

## Implementation Order

1. Board module (foundation)
2. Move validator (parsing and validation logic)
3. Game engine (state management and rules)
4. Display module (rendering)
5. Main game loop (coordination)
6. Unit tests
7. Integration tests
8. Documentation and polish
