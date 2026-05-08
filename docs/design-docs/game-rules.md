# Checkers Game Rules - Design Documentation

## Overview

This document provides comprehensive technical documentation of all checkers rules implemented in the Checkers Game 1420. It serves as both a reference for developers maintaining the codebase and a definitive specification of game behavior.

## Board Representation

### Square Numbering System

The game uses standard checkers numbering with dark squares only:

```
     0   1   2   3   4   5   6   7
   +-+-+-+-+-+-+-+-+
 7 |29 |30 |31 |32 |  ← Row 8 (squares 29-32)
 6 |21 |22 |23 |24 |  ← Row 7 (squares 21-24)
 5 |13 |14 |15 |16 |  ← Row 6 (squares 13-16)
 4 | 5 | 6 | 7 | 8 |  ← Row 5 (squares 5-8)
 3 |(Light squares)  |  ← Row 4 (non-playable)
 2 |(Light squares)  |  ← Row 3 (non-playable)
 1 |(Light squares)  |  ← Row 2 (non-playable)
 0 | 1 | 2 | 3 | 4 |  ← Row 1 (squares 1-4)
   +-+-+-+-+-+-+-+-+
```

**Key Properties**:
- Squares are numbered 1-32 (0-31 internally in array indexing)
- Only dark squares are numbered and playable
- Conversion: square_number = 1 + (row × 4) + position_in_row
- Inverse: row = (square_number - 1) // 4

### Row Mapping

| Squares | Row | Purpose |
|---------|-----|---------|
| 1-4 | 1 | White's kinging row (White pieces reaching row 1 are promoted) |
| 5-8 | 2 | Upper-middle section |
| 9-12 | 3 | Red's initial pieces (bottom half) |
| 13-16 | 4 | Center section (initially empty) |
| 17-20 | 5 | Center section (initially empty) |
| 21-24 | 6 | White's initial pieces (top half) |
| 25-28 | 7 | Upper-middle section |
| 29-32 | 8 | Red's kinging row (Red pieces reaching row 8 are promoted) |

## Piece Types and Constants

### Piece Type Values

```python
EMPTY = 0         # Empty dark square
RED = 1           # Red pawn (regular piece)
RED_KING = 2      # Red king (promoted piece)
WHITE = 3         # White pawn (regular piece)
WHITE_KING = 4    # White king (promoted piece)
```

### Piece Properties

| Piece | Owner | Type | Movement | Capture |
|-------|-------|------|----------|---------|
| RED (1) | Player 1 | Pawn | Forward diagonal only | Forward diagonals |
| RED_KING (2) | Player 1 | King | Any diagonal (forward/backward) | Any diagonal |
| WHITE (3) | Player 2 | Pawn | Forward diagonal only | Forward diagonals |
| WHITE_KING (4) | Player 2 | King | Any diagonal (forward/backward) | Any diagonal |

## Movement Rules

### Regular Piece Movement (Pawns)

**Red Pieces** (RED = 1):
- Move **forward only** (toward row 8, increasing row numbers)
- Move exactly **one dark square diagonally**
- Cannot move backward until promoted to king
- Valid destinations: squares where row increases by 1

**White Pieces** (WHITE = 3):
- Move **forward only** (toward row 1, decreasing row numbers)
- Move exactly **one dark square diagonally**
- Cannot move backward until promoted to king
- Valid destinations: squares where row decreases by 1

### King Movement

**Red Kings** (RED_KING = 2):
- Move **any diagonal direction** (forward or backward)
- Move exactly **one dark square diagonally**
- Row can increase or decrease by 1
- Retains forward movement capability

**White Kings** (WHITE_KING = 4):
- Move **any diagonal direction** (forward or backward)
- Move exactly **one dark square diagonally**
- Row can increase or decrease by 1
- Retains forward movement capability

### Direction Validation

For adjacent moves (non-captures), the validator checks:

```python
# For RED pieces (regular):
if destination_row > current_row:  # Moving forward
    move_is_valid = True

# For WHITE pieces (regular):
if destination_row < current_row:  # Moving forward
    move_is_valid = True

# For ANY king:
move_is_valid = True  # Any direction allowed
```

### Movement Constraints

1. **Source square must be occupied** by the moving piece
2. **Destination square must be empty** (EMPTY = 0)
3. **Must move exactly one square** diagonally for adjacent moves
4. **Direction must be valid** (forward for pawns, any for kings)
5. **Cannot move to invalid squares** (off-board or light squares)

## Capture Rules

### Single Capture

A capture occurs when a piece **jumps over an opponent's piece** to an empty square:

**Distance**: Exactly 2 dark squares diagonally (jumps the intermediate square)

**Mechanics**:
1. Piece moves 2 squares diagonally
2. Exactly one opponent piece must be in the intermediate square
3. Landing square must be empty
4. Captured piece is immediately removed

**Example**:
```
Before: Square 5 = RED, Square 9 = WHITE, Square 13 = EMPTY
Move: 5-13
Process:
  1. Check Square 9 has opponent piece (WHITE) ✓
  2. Check Square 13 is empty ✓
  3. Move RED from 5 to 13
  4. Remove WHITE piece at 9

After: Square 5 = EMPTY, Square 9 = EMPTY, Square 13 = RED
```

### Multi-Capture (Chain Jumps)

If a piece can capture again from its landing square, it may continue capturing:

**Rules**:
1. After each capture, check if the landed piece can make another capture
2. Same piece continues jumping from its new position
3. Each captured piece is removed immediately
4. Pieces cannot be captured twice in the same turn
5. Chain ends when no more captures available

**Example** (3-capture sequence):
```
Initial: 6=RED, 10=WHITE, 14=EMPTY, 18=WHITE, 22=EMPTY, 26=WHITE, 30=EMPTY

Move: 6-14-22-30
Processing:
  1. Jump 6 to 14: capture piece at 10, remove it
  2. From 14, jump to 22: capture piece at 18, remove it
  3. From 22, jump to 30: capture piece at 26, remove it
  (Check: no more captures available from 30)
  
Final: RED at 30, WHITE pieces at 10, 18, 26 removed
```

### Capture Validation

The validator ensures:

1. **Opponent piece exists** at the intermediate square
2. **Intermediate piece belongs to opponent** (not same color)
3. **Landing square is empty**
4. **Valid jump distance** (exactly 2 squares diagonally)
5. **No piece jumped twice** in the same turn
6. **Direction valid** for piece type (pawns: forward only until kinged)

### Capture Intermediate Square Calculation

```python
def get_intermediate_square(from_sq, to_sq):
    """
    Given from and to squares of a 2-square jump,
    calculate the intermediate square that should be captured.
    
    Formula:
    - Get (row, col) of both squares
    - intermediate = ((from_row + to_row) / 2, (from_col + to_col) / 2)
    """
    from_row, from_col = get_coords(from_sq)
    to_row, to_col = get_coords(to_sq)
    
    intermediate_row = (from_row + to_row) // 2
    intermediate_col = (from_col + to_col) // 2
    
    return get_square(intermediate_row, intermediate_col)
```

## Mandatory Capture Rule

### Rule Statement

**If a player has any available capture moves, they MUST make a capture move.** Non-capture moves are illegal when captures are available.

### Implementation

```python
def must_capture(player):
    """
    Check if player is forced to capture.
    
    Returns True if:
    - Player has at least one regular piece that can capture, OR
    - Player has at least one king that can capture
    
    Returns False if:
    - No regular pieces can capture AND
    - No kings can capture
    """
    captures_regular = get_all_captures(player_piece_type)
    captures_kings = get_all_captures(player_king_type)
    
    return len(captures_regular) > 0 or len(captures_kings) > 0
```

### Validation During Move Entry

```python
if move_is_valid:
    if not move.is_capture:
        if has_forced_captures(current_player):
            raise error("Must capture if capture available!")
        allow_move()
    else:
        allow_move()
```

## Kinging Rules

### When Kinging Occurs

A piece is automatically promoted to a king when it reaches the opposite end of the board:

**Red Pieces**: Reaching **row 8** (squares 29-32) → becomes RED_KING
**White Pieces**: Reaching **row 1** (squares 1-4) → becomes WHITE_KING

### Implementation

```python
def apply_move(move):
    piece = board.get_piece(move.from_square)
    
    # Move piece
    board.set_piece(move.from_square, EMPTY)
    board.set_piece(move.to_square, piece)
    
    # Remove captured pieces
    for captured_sq in move.captured_squares:
        board.clear_piece(captured_sq)
    
    # Check for kinging
    row = get_row_from_square(move.to_square)
    
    if piece == RED and row == 8:
        make_king(move.to_square)  # RED → RED_KING
    elif piece == WHITE and row == 1:
        make_king(move.to_square)  # WHITE → WHITE_KING
```

### Timing

- Kinging happens **after the move is completed**
- Happens **even during multi-captures** (if a capture lands on the kinging row)
- Promoted piece **immediately gains king movement** for any subsequent captures
- Once kinged, **piece never reverts** to pawn status

### King Advantages

After kinging, the piece:
- Can move backward as well as forward
- Can make captures in any diagonal direction
- Controls more board positions
- Becomes a strategic asset in endgame

## Game State and Win Conditions

### Game Status Values

```python
STATUS_ONGOING = "ongoing"      # Game still in progress
STATUS_RED_WINS = "red_wins"    # Red player has won
STATUS_WHITE_WINS = "white_wins"  # White player has won
```

### Win Conditions

A player **wins** when the opponent:

1. **Has zero pieces remaining** (all 12 pieces captured), OR
2. **Has no legal moves available** (all pieces blocked or no valid destinations)

### Loss Conditions

A player **loses** when they:

1. **Lose all pieces** (through captures), OR
2. **Cannot move** (all pieces are surrounded or board position is untenable)

### Game End Detection

```python
def is_game_over():
    """Check if current player has lost."""
    
    # Check 1: No pieces left
    if get_piece_count(current_player) == 0:
        return True  # Current player lost all pieces
    
    # Check 2: No legal moves available
    captures_available = has_forced_captures()
    if captures_available:
        return False  # Can make a capture, game continues
    
    regular_moves_available = check_all_regular_moves()
    if not regular_moves_available:
        return True  # No moves of any kind
    
    return False
```

## Turn Management

### Turn Sequence

1. **Current player views board**
2. **Current player enters move**
3. **Move is validated**
4. **Move is applied** (pieces moved, captures removed, kinging checked)
5. **Check game end** (winner determined?)
6. **Switch player** to opponent
7. **Repeat** until game ends

### Player Constants

```python
PLAYER_RED = 1    # Red player (moves first)
PLAYER_WHITE = 2  # White player
```

### Turn Order

- **Red moves first** (always)
- **White moves second**
- **Alternates** until game ends

## Move Notation Specification

Moves are entered using **algebraic notation**:

### Format

```
"<from>-<to>"                    # Single move or capture
"<from>-<to>-<to>..."            # Multi-capture chain
```

### Valid Squares

- Must be integers in range **1-32**
- Must be valid dark squares (no light squares)
- Cannot use invalid square numbers (0, 33+, non-integers)

### Examples

| Notation | Type | Meaning |
|----------|------|---------|
| "5-9" | Regular move | Move from square 5 to square 9 |
| "7-14" | Single capture | Jump from 7 to 14, capturing at 11 |
| "10-6" | King backward | King moves backward from 10 to 6 |
| "5-9-13-17" | Multi-capture | Chain of 3 jumps with 3 captures |

## Legal Move Validation Pipeline

### Validation Sequence

```
Input → Parse → Validate → Apply → Update
   ↓        ↓         ↓        ↓       ↓
User   "5-9" Legality Board  Status
input           Check  Update Check
```

### Parse Phase

1. Split by '-' delimiter
2. Convert to integers
3. Validate each square (1-32)
4. Create Move object with from/to/captured_squares

### Validate Phase

1. Check source square has player's piece
2. Check destination square is empty
3. Validate move type:
   - Adjacent move: diagonal neighbors
   - Jump: 2 squares with opponent piece in between
4. Check direction (forward for pawns, any for kings)
5. Check mandatory capture rule
6. Mark if king moved backward

### Apply Phase

1. Move piece from source to destination
2. Remove captured pieces from board
3. Check for kinging and promote if needed

### Status Check

1. Check if opponent has pieces left
2. Check if opponent has legal moves
3. Determine game status (ongoing/red_wins/white_wins)

## Edge Cases and Special Situations

### Multi-Capture Forced Path

When a piece can make multiple captures, the path is:
- **Not enforced** - player can stop after any capture
- **Continues if available** - piece lands in position for another capture
- **Stops when no more captures** - piece cannot capture further

### King in Middle of Multi-Capture

If a piece reaches the kinging row during a multi-capture:
1. Piece is kinged immediately
2. Can continue capturing (now with king movement)
3. Subsequent captures use king movement rules

**Example**:
```
Red piece on square 21 (row 6)
After jump to 25 (row 7)
Another capture opportunity to 29 (row 8)
Sequence: 21-25-29
After 21-25: not kinged yet
After 25-29: kinged at landing, but move already complete
```

### Blocked Pieces

A piece is "blocked" if:
- It has no adjacent empty squares (for regular moves)
- It has no valid 2-square landing positions (for captures)

When all pieces are blocked and no captures available → Player loses

### En Passant Rules

Checkers does **NOT** have en passant rules (unlike chess).
- Each capture is separate
- No special "in passing" captures

## Implementation Reference

### Key Functions (from move_validator.py)

```python
parse_move(move_string)           # Parse notation to Move object
is_valid_move(move, piece_type)   # Validate move legality
get_available_moves(square, piece_type)  # Get legal moves from square
get_all_captures(piece_type)      # Get all capture moves
must_capture(piece_type)          # Check mandatory capture
```

### Key Functions (from game_engine.py)

```python
apply_move(move)                  # Execute validated move
make_king(square)                 # Promote piece to king
switch_player()                   # Switch current player
is_game_over()                    # Check win conditions
get_status()                      # Return game status
get_piece_count(player)           # Count pieces for player
has_forced_captures(move_validator)  # Check mandatory capture
```

## Summary

The Checkers Game 1420 implements:

✓ Standard 8x8 board with squares 1-32 numbering
✓ Red vs White players with distinct movement rules
✓ Pawn pieces with forward-only movement
✓ King pieces with unrestricted diagonal movement
✓ Single and multi-capture mechanics
✓ Mandatory capture rule enforcement
✓ Automatic kinging when reaching opposite end
✓ Win/loss detection based on pieces and moves
✓ Complete move validation and error checking
✓ Algebraic move notation ("5-9", "7-14-21")

This implementation provides a faithful reproduction of standard American checkers (English draughts) rules.
