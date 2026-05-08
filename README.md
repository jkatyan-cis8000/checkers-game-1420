# Checkers Game 1420

An 8x8 checkers game implementation in Python with turn-based gameplay for two players (Red and White), featuring:
- Standard checkers rules with piece movement and capture mechanics
- Kinging rules (promotion when reaching the opposite end)
- Algebraic notation for move input (e.g., "3-5", "7-14-21")
- Mandatory capture enforcement
- Board display with square numbering (1-32)

## Features

- **Two-Player Gameplay**: Red vs White in a traditional checkers match
- **Standard Rules**: Complete implementation of checkers rules including:
  - Regular piece movement (forward diagonal only)
  - King movement (any diagonal direction)
  - Capture mechanics (jump over opponent pieces)
  - Multi-jump sequences (chain captures in a single turn)
  - Mandatory capture rule enforcement
  - Automatic kinging when pieces reach the opposite end
- **Clear Board Display**: 8x8 board with piece symbols and square numbers
- **Move Notation**: Simple algebraic notation (e.g., "3-5" to move from square 3 to 5)
- **Game State Management**: Tracks pieces, turns, and win conditions
- **Input Validation**: Validates all moves and provides clear error messages

## Installation

### Requirements
- Python 3.7 or later
- No external dependencies required

### Setup
1. Clone or download the repository:
   ```bash
   git clone <repository-url>
   cd checkers-game-1420
   ```

2. Verify Python is installed:
   ```bash
   python --version
   ```

## How to Run

Start the game with:
```bash
python checkers_game.py
```

The game will display an 8x8 checkers board and prompt players to enter moves.

### Example Gameplay Session

```
Red player, enter your move (e.g., '3-5' or '7-14-21'): 9-13
WHITE player, enter your move (e.g., '3-5' or '7-14-21'): 22-17
...
🎉 RED WINS! 🎉
```

## Game Rules Summary

### Board Setup
- **8x8 board** with pieces only on dark squares
- **Squares numbered 1-32** (standard checkers notation)
- **Red pieces** start on squares 1-12 (top portion)
- **White pieces** start on squares 21-32 (bottom portion)
- **Empty squares** 13-20 (middle section initially)

### Board Layout
```
     0   1   2   3   4   5   6   7    (columns)
   +-+-+-+-+-+-+-+-+
 7 |29 |30 |31 |32 |  ← Row 8: White's kinging row
 6 |21 |22 |23 |24 |  ← Row 7
 5 |13 |14 |15 |16 |  ← Row 6
 4 | 5 | 6 | 7 | 8 |  ← Row 5
 3 |(dark squares)  |  ← Row 4: Middle section
 2 |(dark squares)  |  ← Row 3: Middle section
 1 |(dark squares)  |  ← Row 2: Middle section
 0 | 1 | 2 | 3 | 4 |  ← Row 1: Red's kinging row
   +-+-+-+-+-+-+-+-+
```

### Piece Movement

#### Regular Pieces (Pawns)
- **Red pieces**: Move forward (toward row 8) only, one square diagonally
- **White pieces**: Move forward (toward row 1) only, one square diagonally
- **Cannot move backward** unless promoted to king
- **Movement notation**: "3-5" means move from square 3 to square 5

#### Kings
- **Promoted pieces**: Any piece reaching the opposite end becomes a king
- **Movement**: Can move diagonally in any direction (forward OR backward)
- **Same distance rule**: One square at a time (like regular pieces)

### Capture Rules

#### Single Capture
- A piece can **jump over an opponent's piece** to an empty square beyond
- The jumped piece is **immediately removed** from the board
- **Notation**: "7-14" (jump from 7 to 14, capturing the piece in between)

#### Multi-Capture (Chain Jumps)
- If after capturing, a piece can capture again from its landing square, it **may continue** capturing
- **Notation**: "7-14-21-29" (a series of consecutive jumps)
- Captured pieces are removed as each jump is completed

#### Mandatory Capture
- **If a capture move is available, the player MUST make a capture**
- Cannot choose to make a non-capture move when captures are available

### Kinging
- When a regular piece reaches the **last row**:
  - **Red pieces** reaching row 8 (squares 29-32) are promoted to kings
  - **White pieces** reaching row 1 (squares 1-4) are promoted to kings
- Kings gain the ability to move backward as well as forward
- **Kings cannot be demoted** back to regular pieces

### Winning Conditions
A player wins when their opponent:
1. **Has no pieces left** (all pieces have been captured), OR
2. **Has no legal moves available** (all remaining pieces cannot move)

## Move Notation

The game uses simple algebraic notation for entering moves:

### Single Square Move
- **Format**: "from-to"
- **Example**: "3-5" (move from square 3 to square 5)
- **Squares**: Must be valid dark squares (1-32)

### Examples of Valid Moves

#### Regular Move
```
Input: 9-13
Meaning: Move piece from square 9 to square 13 (adjacent diagonal)
```

#### Single Capture
```
Input: 7-14
Meaning: Jump from square 7 to square 14, capturing the piece in between
```

#### Multi-Capture
```
Input: 7-14-21-29
Meaning: Chain of jumps from 7 → 14 → 21 → 29, capturing pieces at intermediate positions
```

### Invalid Moves (Examples)

```
Input: 5-10
Error: "Illegal move: Squares are not adjacent or a valid jump"
Reason: Squares 5 and 10 are too far apart (not adjacent or a 2-square jump)

Input: 15-19
Error: "Illegal move: You must capture if a capture is available!"
Reason: Mandatory capture rule - the player has a capture move available

Input: 1-5
Error: "Illegal move: You don't have a piece at square 1"
Reason: In this turn, it's White's turn, not Red's
```

## Commands

While playing, you can use these commands:

| Command | Description |
|---------|-------------|
| `help` | Display game rules and instructions |
| `reset` | Start a new game |
| `exit` or `quit` | Exit the game |

**Example**:
```
RED player, enter your move (e.g., '3-5' or '7-14-21'): help
```

## Game State and Piece Counts

The game displays current status after each move:

```
Current turn: RED
Red pieces: 12 | White pieces: 10
```

This shows:
- **Current turn**: Whose turn it is to move
- **Piece counts**: Number of pieces each player has remaining

## Piece Symbols

The board uses these symbols:

| Symbol | Meaning |
|--------|---------|
| `R` | Red pawn |
| `RK` | Red king |
| `W` | White pawn |
| `WK` | White king |
| `.` | Empty dark square |
| ` ` (space) | Light square (not playable) |

## Testing and Verification

The game includes test files to verify correctness:

```bash
# Run board tests
python -m pytest test_board.py -v

# Run move validator tests
python -m pytest test_move_validator.py -v
```

## Architecture

The game is organized into modular components:

- **board.py**: Board state management (piece positions, square numbering)
- **game_engine.py**: Game logic (rules enforcement, turn management, win conditions)
- **move_validator.py**: Move parsing and validation (notation parsing, move legality)
- **display.py**: Console rendering (board display, messages, status)
- **checkers_game.py**: Main game coordinator (game loop, user interaction)

For detailed architecture information, see [ARCHITECTURE.md](ARCHITECTURE.md).

## Documentation

Additional documentation is available in the `docs/` directory:

- **docs/design-docs/board.md**: Board representation and implementation details
- **docs/design-docs/game_engine.md**: Game engine design and rules implementation
- **docs/design-docs/display-module.md**: Display module design and rendering strategy

## Example Game Walkthrough

### Initial Board State
```
Red starts with pieces on squares 1-12 (top).
White starts with pieces on squares 21-32 (bottom).
Empty squares 13-20 (middle).
Red moves first.
```

### Sample Game Sequence
```
Move 1: RED: 9-13   (Red moves from 9 to 13)
Move 2: WHITE: 22-17 (White moves from 22 to 17)
Move 3: RED: 5-9    (Red moves from 5 to 9)
Move 4: WHITE: 17-13 (White captures at 13)
        - White captures the red piece at square 13
Move 5: RED: 4-8    (Red moves from 4 to 8)
...
```

## Troubleshooting

### "Invalid move format"
- **Issue**: Move notation is incorrect
- **Solution**: Use format "from-to", e.g., "5-9" or "7-14-21"

### "You must capture if a capture is available!"
- **Issue**: Attempted non-capture move when captures are available
- **Solution**: Check the board for available jumps and make a capture move

### "You don't have a piece at square X"
- **Issue**: Tried to move from a square that doesn't have your piece
- **Solution**: Verify it's your turn and you selected a square with your own piece

### "Illegal move: Square X is invalid"
- **Issue**: Entered a square number outside 1-32 range
- **Solution**: Only dark squares (1-32) are valid in checkers

## Future Enhancements

Potential improvements for the game:

- **Save/Load Games**: Ability to save and resume games
- **AI Opponent**: Computer opponent with varying difficulty levels
- **Game Statistics**: Track wins, losses, and move sequences
- **Graphical Interface**: GUI version with mouse input
- **Network Play**: Multiplayer over network/internet
- **Move Hints**: Suggest available moves for learning players

## Contributing

Feel free to extend the game with additional features or improvements.

## License

This checkers game is provided as-is for educational and recreational purposes.
