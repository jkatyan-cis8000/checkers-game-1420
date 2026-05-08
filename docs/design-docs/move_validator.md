# Move Validator Module Design

## Overview

The `move_validator.py` module provides the core move parsing and validation logic for the Checkers game. It includes:

1. **Move class**: A data structure representing a parsed move with source, destination, and captured pieces
2. **MoveValidator class**: Validates moves according to checkers rules and parses algebraic notation

## Key Design Decisions

### Board Coordinate System

The validator uses a coordinate system mapping between:
- **Algebraic notation**: Squares numbered 1-32 (standard checkers notation for dark squares only)
- **Row/Column coordinates**: (row: 0-7, col: 0-3) representing position within rows of dark squares

**Board Layout**:
```
Row 7 (top):    29  30  31  32  (WHITE kings start here)
Row 6:          21  22  23  24
Row 5:          (white board squares - skipped)
Row 4:          (white board squares - skipped)
Row 3:          17  18  19  20
Row 2:          13  14  15  16
Row 1:          5   6   7   8
Row 0 (bottom): 1   2   3   4   (RED pieces start here)
```

This coordinate system enables:
- O(1) adjacency checks using row/column arithmetic
- Easy direction validation (RED moves up: row increases; WHITE moves down: row decreases)
- Efficient jump detection (checking 2-square distances)

### Move Parsing Strategy

The validator uses a two-phase approach:

1. **Parse Phase** (`parse_move()`):
   - Splits move string by '-' to extract square sequence
   - Validates all squares are in valid range (1-32)
   - Determines if move is a capture by checking distances
   - Extracts captured squares from multi-jump sequences

2. **Validation Phase** (`is_valid_move()`):
   - Verifies source square has the correct piece type
   - Confirms destination is empty
   - Validates directional constraints
   - Verifies captured pieces are opponent pieces
   - Sets `is_king_move` flag if king moved backward

This separation allows the game engine to:
- Parse user input without piece type information
- Validate moves against current board state
- Reuse validation for move generation

### Distance Calculations

The validator defines three types of moves by distance:

1. **Adjacent moves** (1 square diagonally):
   - Regular pieces: forward only
   - Kings: any direction
   - Non-capturing

2. **Jump moves** (exactly 2 squares diagonally):
   - Must jump over exactly one opponent piece
   - Regular pieces: forward only
   - Kings: any direction
   - Capturing

3. **Multi-jump moves** (multiple jumps in sequence):
   - Each jump must be exactly 2 squares
   - Build captured_squares list from intermediate squares
   - Used for forced capture chains

Distance validation uses:
```python
row_diff = abs(from_row - to_row)
col_diff = abs(from_col - to_col)

# Adjacent: row_diff == 1 AND col_diff == 1
# Jump: row_diff == 2 AND col_diff == 2
```

### Direction Validation

Direction rules are enforced based on piece type and movement:

**RED pieces** (piece_type = RED or RED_KING):
- Move "up" on the board (increasing row numbers)
- Regular pieces (RED): forward only (row must increase)
- Kings (RED_KING): any diagonal direction

**WHITE pieces** (piece_type = WHITE or WHITE_KING):
- Move "down" on the board (decreasing row numbers)
- Regular pieces (WHITE): forward only (row must decrease)
- Kings (WHITE_KING): any diagonal direction

This is implemented via:
```python
if piece_type in (RED, RED_KING):
    is_forward = to_row > from_row  # true = forward
else:
    is_forward = to_row < from_row  # true = forward
```

The `is_king_move` flag is set when a king moves backward (opposite of normal forward direction).

## API Reference

### Move Class

```python
@dataclass
class Move:
    from_square: int          # Source square (1-32)
    to_square: int            # Destination square (1-32)
    captured_squares: List[int]  # Squares of captured pieces
    is_capture: bool          # True if move captures
    is_king_move: bool        # True if king moved backward
```

### MoveValidator Methods

#### `__init__(board: Board)`
Initialize the validator with a board instance.

#### `parse_move(move_string: str) -> Move`
Parse algebraic notation string into Move object.

**Examples**:
- `"5-14"` - Move from square 5 to 14 (adjacent)
- `"5-19"` - Move from square 5 to 19 (jump, capturing at 14)
- `"6-20-30"` - Multi-jump from 6 to 20 to 30 (capturing at 14 and 24)

**Raises**: `ValueError` if format is invalid or squares are out of range

#### `is_valid_move(move: Move, piece_type: int) -> bool`
Validate a move for a specific piece type.

**Checks**:
- Source square contains the correct piece type
- Destination square is empty
- Direction is valid for piece type
- Captured pieces are opponent pieces
- Sets `is_king_move` flag

**Returns**: True if move is legal

**Raises**: `ValueError` with descriptive message if move is illegal

#### `get_available_moves(square: int, piece_type: int) -> List[Move]`
Get all legal non-capture moves from a square.

Returns all adjacent diagonal moves that don't violate direction rules.

**Used by**: Game engine for generating legal move options

#### `get_all_captures(piece_type: int) -> List[Move]`
Get all available capture moves for a piece type.

Searches all board squares for pieces of the given type and finds all capture moves.

**Used by**: Game engine to check if captures are mandatory

#### `must_capture(piece_type: int) -> bool`
Check if any captures are available for a piece type.

In checkers, if captures are available, they are mandatory. This method enables the game engine to enforce that rule.

**Returns**: True if at least one capture move exists

## Implementation Notes

### Coordinate Mapping

The `_SQUARE_COORDS` dictionary hardcodes the mapping between squares and (row, col) coordinates. This was chosen over computed row/col functions for:
- **Performance**: O(1) lookup instead of conditional logic
- **Correctness**: No risk of indexing errors in mathematical calculations
- **Maintainability**: Clear, explicit board layout

The mapping includes only valid dark squares:
```python
_SQUARE_COORDS = {
    # Row 0
    1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (0, 3),
    # Row 1
    5: (1, 0), 6: (1, 1), 7: (1, 2), 8: (1, 3),
    # ... etc
}
```

### Color Detection

Piece color is determined by piece type:
```python
RED = 1        (regular red piece)
RED_KING = 2   (red king)
WHITE = 3      (regular white piece)
WHITE_KING = 4 (white king)
```

The `_same_color()` helper groups by ranges:
- Red pieces: (1, 2)
- White pieces: (3, 4)

### Multi-Jump Handling

Multi-jumps are processed by:
1. Parsing square sequence: `[5, 19, 31]`
2. Validating each hop is exactly 2 squares: `_is_jump(5, 19)` and `_is_jump(19, 31)`
3. Extracting captured squares for each hop
4. Building the complete captured_squares list

This approach naturally extends to arbitrarily long jump chains.

## Edge Cases Handled

1. **Invalid squares** - Raises error if square is outside 1-32
2. **Non-adjacent moves** - Distinguishes between adjacent and jump distances
3. **Backward moves** - Rejected for regular pieces, allowed (with flag) for kings
4. **Friendly fire** - Cannot capture own pieces
5. **Landing on occupied square** - Destination must be empty
6. **Empty source square** - Raises error if source doesn't contain expected piece
7. **Incomplete jumps** - Each hop in multi-jump must be exactly 2 squares

## Testing Strategy

The implementation was tested with:
- **Basic moves**: Adjacent forward moves for regular pieces
- **Backward moves**: Rejection for regular pieces, acceptance for kings
- **Captures**: Single jumps with opponent pieces
- **Multi-captures**: Chain jumps in sequence
- **Invalid moves**: All edge cases above

Tests verified:
- Correct move parsing
- Direction validation
- Capture detection
- King flag setting
- Error messages for illegal moves

## Integration with Game Engine

The MoveValidator integrates with GameEngine by:

1. **Parsing user input**: `move = validator.parse_move("5-14")`
2. **Validating legality**: `validator.is_valid_move(move, piece_type)`
3. **Generating legal moves**: `moves = validator.get_available_moves(square, piece_type)`
4. **Checking capture rules**: `if validator.must_capture(player_type): ...`

The GameEngine uses the Move object's `captured_squares` list to remove captured pieces from the board after applying the move.

## Future Enhancements

Potential improvements for future iterations:

1. **Move legality caching**: Cache available moves to avoid recalculating
2. **Forced chain detection**: Detect if a move must continue with additional captures
3. **Move generation optimization**: Parallel move generation for AI
4. **Move notation variants**: Support additional notation styles (e.g., coordinate notation)
5. **Undo support**: Track intermediate board states during multi-jumps
