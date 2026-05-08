# Display Module Design Document

## Overview

The display module (`display.py`) is responsible for rendering the checkers game board, piece positions, game status, and player messages to the console in a clear, readable format.

## Key Design Decisions

### 1. Checkers Board Numbering (1-32)

**Decision**: Use standard checkers numbering convention where only dark squares are numbered 1-32.

**Rationale**:
- Aligns with real-world checkers notation and makes the game familiar to checkers players
- Simplifies game logic by avoiding light square coordinates
- Makes move input intuitive (e.g., "3-5" instead of complex row-column pairs)

**Implementation**:
- The board is 8x8 with pieces only on dark squares (32 dark squares total)
- Dark squares follow a checkerboard pattern: `(row + col) % 2 == 0`
- Each row contains 4 dark squares
- Row layout:
  - Row 0: squares 1-4   (dark at columns 0,2,4,6)
  - Row 1: squares 5-8   (dark at columns 1,3,5,7)
  - Row 2: squares 9-12  (dark at columns 0,2,4,6)
  - ...continuing pattern...
  - Row 7: squares 29-32 (dark at columns 1,3,5,7)

### 2. Piece Symbols

**Decision**: Use single-letter symbols with optional 'K' suffix for kings.

- `R` = Red regular piece
- `RK` = Red king
- `W` = White regular piece
- `WK` = White king
- `.` = Empty dark square
- Space = Light square (non-playable)

**Rationale**:
- Highly visible and easy to distinguish at a glance
- Compact representation fits well in terminal display
- Unambiguous: no confusion between pieces and numbers

### 3. Board Rendering Strategy

**Decision**: Display as ASCII table with:
- Grid lines for visual clarity
- Column and row indices for reference
- Clear separation between dark and light squares
- Square numbers visible only on dark squares

**Format**:
```
     0   1   2   3   4   5   6   7    (columns)
   +-+-+-+-+-+-+-+-+
 0 | . | R |   | W |
   +-+-+-+-+-+-+-+-+
 1 | W |   | . |   |
   +-+-+-+-+-+-+-+-+
...
```

**Rationale**:
- Terminal users immediately see the board layout
- Row and column indices help understand piece positions
- Light squares shown as spaces to emphasize dark-square-only play
- Grid lines provide visual structure without clutter

### 4. Status Display

**Decision**: Show in separate section after board:
- Current player (RED or WHITE)
- Game status (Ongoing, Red Wins, White Wins)
- Piece counts for each player

**Rationale**:
- Separates game state from board visualization
- Quick way to verify whose turn it is
- Piece count serves as indirect score indicator (losing pieces = losing)

### 5. Message Output Functions

**Decision**: Provide specialized functions for different message types:
- `show_message()` - General game messages
- `show_move_result()` - Display move outcomes
- `show_illegal_move()` - Reject invalid moves
- `show_invalid_input()` - Input parsing errors
- `show_game_over()` - Game end announcement
- `show_prompt()` - Player input prompt

**Rationale**:
- Consistent messaging throughout game
- Clear error messages help player understand problems
- Specialized functions allow visual formatting per message type
- Easy to modify presentation without changing game logic

## Module Functions

### Core Board Rendering

#### `render_board(board) -> str`
- Returns formatted board string (not printing directly)
- Allows flexibility: can print, log, or store output
- Converts Board object to visual representation

#### `show_board(board) -> None`
- Prints board to console
- Wrapper around `render_board()`
- Called after each move

#### `get_square_position(square_num) -> tuple`
- Helper: converts square number (1-32) to (row, col)
- Used internally for board rendering
- Validates square range (1-32)

#### `get_piece_symbol(piece_type) -> str`
- Helper: converts piece type constant to symbol
- Maps: EMPTY→'.', RED→'R', RED_KING→'RK', WHITE→'W', WHITE_KING→'WK'

### Game Status Display

#### `show_game_status(engine) -> None`
- Displays current player turn
- Shows game status (ongoing/red_wins/white_wins)
- Displays piece count for each player
- Called each turn before prompting for move

### Player Communication

#### `show_message(message) -> None`
- Simple message display
- Used for general game information

#### `show_move_result(move, is_capture, is_king) -> None`
- Displays move outcome with details
- Shows captured pieces if applicable
- Shows king promotion if applicable

#### `show_prompt(player) -> None`
- Displays input prompt with player color
- Format: "RED player, enter your move (e.g., '3-5'): "

#### `show_illegal_move(message) -> None`
- Shows why move was rejected
- Prefixed with error indicator

#### `show_invalid_input(message) -> None`
- Shows input parsing errors
- Helps player understand correct format

#### `show_game_over(winner) -> None`
- Announces game end with winner
- Formatted prominently

#### `show_game_start() -> None`
- Welcome banner at game start
- Explains basic rules and input format

#### `show_help() -> None`
- Detailed rules and instructions
- Available to player during game

## Constants

Module defines piece and player constants to avoid circular imports:
- Piece types: `EMPTY`, `RED`, `RED_KING`, `WHITE`, `WHITE_KING`
- Players: `PLAYER_RED`, `PLAYER_WHITE`

These must match corresponding constants in `board.py` and `game_engine.py`.

## Integration Points

### With Board Module
- Calls `board.get_piece(square)` for each square 1-32
- Calls `board.get_board_state()` if batch retrieval needed

### With Game Engine
- Calls `engine.get_current_player()` for turn display
- Calls `engine.get_status()` for game status
- Calls `engine.get_available_pieces_count(player)` for piece counts

### With Move Validator
- Displays `Move` objects returned by validator
- Accesses `move.from_square`, `move.to_square`, `move.captured_squares`

### With Main Game Loop
- Called by `CheckersGame` to display board and status each turn
- Receives user input prompts from main loop
- Displays move validation results and error messages

## Non-Functional Requirements

### Readability
- Clear visual layout with grid structure
- Piece symbols easily distinguishable
- Square numbers clearly visible on dark squares
- Status information concise but complete

### Performance
- Board rendering is O(64) - one iteration per board square
- No caching needed - board display is lightweight
- Suitable for real-time display each turn

### Maintainability
- Well-documented functions with clear docstrings
- Helper functions (`get_square_position`, `get_piece_symbol`) separate concerns
- Constants defined at module top for easy configuration
- No hardcoded magic numbers in board layout calculations

### Extensibility
- `render_board()` returns string, allowing custom formatting
- Message functions parameterized, allowing message customization
- Color output could be added via escape codes in future

## Testing Considerations

The display module should be tested by:
1. **Visual inspection** - Human review of rendered board
2. **Integration testing** - Full game with board/engine
3. **Edge cases**:
   - Board with no pieces
   - Board with only kings
   - Board with all pieces captured
   - Full starting position
   - Various mid-game positions

Note: Display module is primarily I/O focused and difficult to unit test in isolation. Integration testing with actual Board and GameEngine objects is recommended.

## Future Enhancements

Possible improvements (not in current scope):
- Color output using ANSI codes (red/white piece display)
- Move history/notation display
- Hint system (show legal moves)
- Replay mode (show previous game states)
- Unicode symbols (♔ ♕ ♚ ♛)
- Configuration for board display style (compact/verbose)
