# Game Coordinator Design (CheckersGame)

## Overview

The `CheckersGame` class in `checkers_game.py` serves as the main orchestrator for the Checkers game. It ties together all components (Board, GameEngine, MoveValidator, Display) and runs the complete game loop with user interaction.

## Architecture

### Component Orchestration

```
CheckersGame
├── Board (game state)
├── GameEngine (turn management, rules enforcement)
├── MoveValidator (move parsing and validation)
└── Display (rendering and messaging)
```

The CheckersGame class:
1. **Initializes** all components
2. **Manages** the main game loop
3. **Processes** user input
4. **Validates** moves through MoveValidator
5. **Applies** moves through GameEngine
6. **Detects** game end conditions
7. **Enforces** mandatory capture rules

## Key Design Decisions

### 1. Input Handling Pipeline

The game uses a three-stage pipeline for move processing:

```
User Input → Parse & Validate → Apply → Check End Conditions
```

**get_player_move()**: Captures raw user input
- Handles empty input
- Recognizes commands: "help", "reset", "exit"
- Supports Ctrl+C gracefully

**parse_and_validate_move()**: Parses and validates move notation
- Parses "3-5" and "7-14-21" notation via MoveValidator
- Checks piece ownership (player must move own piece)
- Enforces mandatory capture rule
- Returns None for invalid moves with error message

**apply_move()**: Applies validated move to board
- Delegates to GameEngine.apply_move()
- Handles piece movement, captures, and kinging automatically
- Displays move result with capture/promotion info

### 2. Mandatory Capture Enforcement

Checkers rules require capturing if captures are available. The validation happens in two places:

1. **Before move approval** (parse_and_validate_move):
   - Check if captures exist for current player
   - Reject non-capture moves if captures available

2. **Piece-level validation**:
   - MoveValidator.is_valid_move() validates the move itself
   - GameEngine.has_forced_captures() checks if captures available

### 3. Game End Detection

The `check_game_end()` method checks three conditions:

1. **No pieces left**: Current player eliminated all opponent pieces
2. **No forced captures available**: Neither player can capture
3. **No legal moves available**: Current player has no moves at all

The first player unable to move loses.

### 4. Error Handling Strategy

Clear, user-friendly error messages for:
- **Invalid input**: Empty moves, malformed notation
- **Illegal moves**: Wrong piece, backwards regular piece, blocked path
- **Rule violations**: Forced captures ignored, moving opponent piece

All errors allow the player to retry without penalty.

### 5. Game Loop Structure

The main loop follows this pattern:

```python
while not game_over:
    display_board()
    display_status()
    
    move_input = get_player_move()  # Can be move or command
    
    if command:
        handle_command()  # help, reset, exit
        continue
    
    move = parse_and_validate_move(move_string)
    if not move:
        continue  # Invalid move, retry
    
    apply_move(move)
    
    if check_game_end():
        break
    
    engine.switch_player()
```

## Implementation Details

### Piece Type Tracking

The coordinator works with piece types from Board:
- `RED` (1): Red pawn
- `RED_KING` (2): Red king
- `WHITE` (3): White pawn
- `WHITE_KING` (4): White king

### Player Constants

From GameEngine:
- `PLAYER_RED` (1)
- `PLAYER_WHITE` (2)

### Move Validation Flow

```
User Input "3-5"
    ↓
MoveValidator.parse_move() → Move object
    ↓
Check piece ownership
    ↓
MoveValidator.is_valid_move() → Verify legality
    ↓
Check mandatory capture rule
    ↓
Apply move (if valid)
```

## Supported Features

### Core Features
- ✅ Two-player turn-based gameplay
- ✅ Move notation parsing (3-5, 7-14-21)
- ✅ Move validation and legality checking
- ✅ Piece capturing and removal
- ✅ Automatic kinging at back row
- ✅ Mandatory capture enforcement
- ✅ Game end detection
- ✅ Clear board display and status

### User Commands
- ✅ "help" - Display game rules and move notation
- ✅ "reset" - Start new game
- ✅ "exit" / "quit" - Quit game
- ✅ Ctrl+C - Graceful exit

### Error Messages
- ✅ Invalid input handling
- ✅ Illegal move explanations
- ✅ Mandatory capture violations
- ✅ Piece ownership validation

## Testing Considerations

### Test Scenarios
1. Basic moves: 3-5 (empty board space)
2. Captures: 7-14 (jump over opponent)
3. Multi-jump: 7-14-21 (chain captures)
4. Kinging: Move to back row
5. Forced captures: Reject regular moves when captures available
6. Game end: All pieces captured, no moves available
7. Invalid moves: Backwards regular piece, blocked path
8. Commands: help, reset, exit

### Known Limitations
- No undo feature (can be added as extension)
- No game save/load (can be added)
- No AI opponent (human vs human only)

## File Changes

### New Files
- `checkers_game.py` - Main game coordinator class

### Modified Files
- `display.py` - Fixed method name from `get_available_pieces_count()` to `get_piece_count()`

## Integration

The CheckersGame class integrates with existing modules:
1. **Board** (board.py) - Piece state management
2. **GameEngine** (game_engine.py) - Game rules and state
3. **MoveValidator** (move_validator.py) - Move parsing and validation
4. **Display** (display.py) - Rendering and user messages

No changes needed to other modules as they provide complete APIs.

## Usage

```python
from checkers_game import CheckersGame

game = CheckersGame()
game.run_game_loop()
```

Or from command line:
```bash
python checkers_game.py
```

## Future Enhancements

1. **Undo feature**: Store move history, allow undo
2. **Game persistence**: Save/load game state
3. **AI opponent**: Simple AI using minimax
4. **Move suggestions**: Show available moves for current piece
5. **Statistics**: Track games, win rates
6. **Network play**: Multiplayer over network
