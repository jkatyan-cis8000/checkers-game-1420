# Board Module Design Document

## Overview

The Board class is the foundation of the Checkers game, responsible for representing and managing the state of an 8x8 checkerboard. It uses standard checkers numbering (1-32) where only dark squares are numbered.

## Design Rationale

### Standard Checkers Numbering

The board uses algebraic notation where squares are numbered 1-32, representing only the dark squares of an 8x8 checkerboard. This is the standard convention in checkers and makes move notation intuitive.

```
Row 8: 29  30  31  32
Row 7: 21  22  23  24
Row 6: 13  14  15  16
Row 5: 5   6   7   8
Row 4: (white squares - skipped)
Row 3: (white squares - skipped)
Row 2: (white squares - skipped)
Row 1: 1   2   3   4
```

### Piece Representation

Pieces are stored as integer constants for performance and clarity:
- `0` (EMPTY): Empty square
- `1` (RED): Red pawn piece
- `2` (RED_KING): Red king piece
- `3` (WHITE): White pawn piece
- `4` (WHITE_KING): White king piece

### Internal Storage

The board state is stored as a list of 32 integers, where:
- Index 0 corresponds to square 1
- Index 31 corresponds to square 32

This provides O(1) lookup and update time complexity while maintaining the 1-32 numbering convention through simple index offset (square - 1).

## Initial Board Setup

Following standard checkers rules:
- **Red pieces** occupy squares 1-12 (top three rows)
- **White pieces** occupy squares 21-32 (bottom three rows)
- **Empty squares** are 13-20 (middle two rows)

## Public API

### Initialization
- `__init__()`: Create a new board with standard starting position
- `reset_board()`: Reset the board to standard starting position

### Piece Operations
- `get_piece(square)`: Retrieve piece type at a square
- `set_piece(square, piece)`: Place a piece on a square
- `clear_piece(square)`: Remove a piece from a square
- `clear_board()`: Remove all pieces from the board

### State Inspection
- `get_board_state()`: Return a copy of the board state as a list
- `is_valid_square(square)`: Validate if a square number is in range 1-32
- `count_pieces(piece_type)`: Count pieces of a specific type
- `count_player_pieces(player)`: Count all pieces (pawns + kings) for a player

### Utilities
- `copy()`: Create a deep copy of the board for move validation and lookahead

## Key Implementation Details

### Error Handling

The Board class validates all inputs:
- Square numbers must be in range 1-32
- Piece types must be one of the constants (EMPTY, RED, RED_KING, WHITE, WHITE_KING)
- Clear error messages are provided for invalid operations

### Index Offset Convention

All public methods use 1-32 square numbering. Internal conversion to 0-31 array indices is handled transparently via `square - 1`. This ensures the API is intuitive while maintaining efficient storage.

### Immutability of Copies

The `copy()` method uses `deepcopy()` to ensure that modifying a copied board doesn't affect the original. This is critical for move validation and game tree exploration.

### Constants Exported

Module-level constants are exported for use by other modules:
```python
EMPTY = 0
RED = 1
RED_KING = 2
WHITE = 3
WHITE_KING = 4
```

## Dependencies

- `copy.deepcopy`: Used for creating independent board copies

## Testing Considerations

The Board class should be tested with:
1. Board initialization and reset
2. Piece placement and retrieval
3. Invalid square/piece handling (boundary conditions)
4. Piece counting for game end detection
5. Board copying (verify independence)
6. Integration with other modules (MoveValidator, GameEngine)

## Future Extensions

Possible enhancements for future versions:
- Compressed board representation (bitmaps) for performance-critical applications
- Board history tracking for move undo functionality
- Square-to-board-position conversion for display/rendering
