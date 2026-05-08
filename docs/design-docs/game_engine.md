# GameEngine Design Documentation

## Overview

The `GameEngine` class is the core logic engine for the Checkers game. It manages game state, enforces rules, applies moves, handles piece promotion (kinging), and detects game-end conditions.

## Responsibility

The GameEngine is responsible for:
1. **Game State Management**: Track the current player turn, game status, and board state
2. **Move Application**: Update the board when moves are made, including piece movement and capture handling
3. **Kinging Rules**: Promote pieces to kings when they reach the opposite end of the board
4. **Game End Detection**: Determine when the game is won or lost
5. **Forced Capture Rules**: Coordinate with MoveValidator to enforce mandatory captures

## Architecture

### Class Structure

```python
class GameEngine:
    PLAYER_RED = 1
    PLAYER_WHITE = 2
    
    STATUS_ONGOING = "ongoing"
    STATUS_RED_WINS = "red_wins"
    STATUS_WHITE_WINS = "white_wins"
```

### Core State

- **board**: A Board instance representing the current game state
- **current_player**: Either PLAYER_RED (1) or PLAYER_WHITE (2)
- **status**: One of the STATUS_* constants

### Key Methods

#### State Management
- `__init__(board)`: Initialize the engine with a board
- `get_current_player()`: Returns the current player
- `switch_player()`: Alternates between RED and WHITE players
- `reset_game()`: Resets to initial state

#### Move Application
- `apply_move(move)`: Executes a move, updating piece positions and removing captured pieces
- `make_king(square)`: Promotes a piece to king at the given square
- `remove_captured_pieces(move)`: Removes captured pieces from the board

#### Game Status
- `get_status()`: Returns current game status
- `is_game_over()`: Checks if the game has ended
- `get_piece_count(player)`: Returns number of remaining pieces for a player
- `get_captured_pieces_count(player)`: Returns number of captured pieces for a player
- `get_game_info()`: Returns comprehensive game state dictionary

#### Move Validation (with MoveValidator)
- `get_legal_moves(move_validator)`: Gets all legal moves for current player
- `has_forced_captures(move_validator)`: Checks if player must capture

## Design Decisions

### 1. Board Ownership
The GameEngine takes a Board instance as a dependency rather than creating its own. This allows:
- The board to be managed externally and shared if needed
- Easier testing with pre-configured board states
- Separation of concerns between board representation and game logic

### 2. Move Representation
Moves are expected to be Move objects (from move_validator module) containing:
- `from_square`: Source square (1-32)
- `to_square`: Destination square (1-32)
- `captured_squares`: List of squares with captured pieces
- `is_capture`: Boolean indicating if it's a capture move
- `is_king_move`: Boolean indicating if a king moved backward

This allows the engine to:
- Handle both regular and multi-jump moves uniformly
- Know exactly which pieces to remove without recalculating

### 3. Kinging Logic
The engine uses a helper method `_should_be_kinged()` that:
- Takes a square and player as inputs
- Converts the square number to a row number
- Checks if the row matches the kinging row for that player

Kinging rows:
- Red (player 1): Row 8 (squares 29-32)
- White (player 2): Row 1 (squares 1-4)

### 4. Game End Detection
The engine detects game end in two ways:
1. **No Pieces**: A player with 0 pieces has lost
2. **No Legal Moves**: A player with no legal moves has lost (requires MoveValidator)

The `is_game_over()` method checks piece count immediately. Full game-end detection requires the game coordinator to use MoveValidator's `get_all_moves()` to check for available moves.

### 5. Forced Captures
The `has_forced_captures()` method delegates to MoveValidator's `get_all_captures()` method to determine if a player must capture. This keeps capture logic centralized in the validator.

### 6. Player Constants
We use simple integer constants for players (PLAYER_RED=1, PLAYER_WHITE=2) rather than enums to:
- Keep the code lightweight
- Match piece type constants naturally (RED=1, WHITE=3)
- Provide mappings via PLAYER_TO_PIECE and PLAYER_TO_KING dictionaries

## Dependencies

### Internal
- `board.py`: Board class and piece type constants (EMPTY, RED, RED_KING, WHITE, WHITE_KING)

### External (used but not directly imported)
- `move_validator.py`: Move class and MoveValidator class (passed as parameters)
- `checkers_game.py`: Main game coordinator (uses this engine)

## Assumptions

1. **Board Validity**: The engine assumes the board passed to it is in a valid state
2. **Move Validity**: The engine expects valid Move objects from MoveValidator; it doesn't re-validate
3. **Square Ranges**: All squares are expected to be in the range 1-32

## Testing Strategy

### Unit Tests
- Test player switching
- Test piece counting
- Test kinging detection for all rows
- Test kinging promotion
- Test move application
- Test game state transitions

### Integration Tests
- Test complete game scenarios with MoveValidator integration
- Test forced captures with multi-jump sequences
- Test game-end detection (no pieces and no moves)
- Test piece capture and removal

### Edge Cases
- Moving pieces at board edges
- Moving pieces adjacent to the kinging row
- Capturing pieces at board edges
- All pieces of one type captured

## Interaction with Other Modules

### With Board
The engine uses these Board methods:
- `get_piece(square)`: Get piece at a square
- `set_piece(square, piece)`: Place a piece
- `clear_piece(square)`: Remove a piece
- `count_player_pieces(player)`: Count pieces for a player

### With MoveValidator
The engine expects MoveValidator to provide:
- `Move` class with: from_square, to_square, captured_squares, is_capture, is_king_move
- `get_available_moves(square, piece)`: Get legal moves from a square
- `get_all_captures(piece_type)`: Get all capture moves available
- `get_all_moves(piece_type)`: Get all legal moves available

### With CheckersGame
The game coordinator uses GameEngine for:
- `apply_move(move)`: Execute a player's move
- `switch_player()`: Alternate turns
- `get_status()`: Check game status
- `get_legal_moves(validator)`: Get available moves
- `is_game_over()`: Detect game end

## Future Enhancements

1. **Move History**: Track all moves made for replay/undo functionality
2. **Stalemate Detection**: Implement more sophisticated draw detection
3. **AI Integration**: Add scoring methods for AI players to evaluate board states
4. **Move Suggestions**: Provide legal move suggestions for players
5. **Game Serialization**: Save/load game state for persistent storage

## Code Quality Notes

- All methods include comprehensive docstrings with Args, Returns, and Raises
- Error handling raises ValueError with descriptive messages
- Code follows PEP 8 style guidelines
- Methods are focused and single-responsibility
- Constants are clearly defined at class level
