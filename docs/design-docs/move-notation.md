# Move Notation - Design Documentation

## Overview

This document specifies the move notation system used in Checkers Game 1420. It defines how players input moves, how the system parses and interprets move strings, and the technical implementation details.

## Notation Format Specification

### Basic Format

All moves use the algebraic notation format:

```
<from>-<to>
```

Where:
- `<from>` = source square number (1-32)
- `-` = hyphen separator
- `<to>` = destination square number (1-32)

### Examples

| Notation | Meaning | Move Type |
|----------|---------|-----------|
| `5-9` | Move from square 5 to square 9 | Regular move |
| `7-14` | Jump from square 7 to square 14 | Single capture |
| `10-6` | Move from square 10 to square 6 | King backward move |
| `5-9-13` | Jump from 5 to 9 to 13 | Double capture |
| `7-14-21-29` | Jump 7→14→21→29 | Triple capture |

## Single Notation Forms

### Regular Move: "from-to"

Used for non-capturing movement.

**Format**: `<from>-<to>`

**Examples**:
```
"5-9"    ✓ Valid: move from 5 to 9
"13-17"  ✓ Valid: move from 13 to 17
"29-25"  ✓ Valid: king move backward
```

**Constraints**:
- Squares must be adjacent diagonally
- Destination must be empty
- Move direction must be valid for piece type

### Single Capture: "from-to"

When two squares are exactly 2 dark squares apart with an opponent piece in between.

**Format**: `<from>-<to>`

**Examples**:
```
"5-13"   ✓ Valid: capture from 5 to 13
"14-10"  ✓ Valid: capture from 14 to 10
"25-21"  ✓ Valid: king captures backward
```

**Intermediate Capture**:
- The system automatically detects the intermediate square
- Piece at intermediate square is removed
- Must be opponent's piece

**Example**:
```
Notation: "7-14"
Board: 7=RED, 11=WHITE, 14=EMPTY
Result: RED moves to 14, WHITE piece at 11 is captured
         Intermediate square (11) automatically calculated
```

### Multi-Capture: "from-to-to-..."

Chain of consecutive jumps in a single turn.

**Format**: `<from>-<to1>-<to2>-<to3>...`

**Examples**:
```
"5-9-13"        ✓ Valid: 2-capture sequence (5→9→13)
"7-14-21-29"    ✓ Valid: 3-capture sequence
"10-6-2"        ✓ Valid: king captures backward twice
"5-9-13-17-21"  ✓ Valid: 4-capture sequence
```

**Rules**:
- Each consecutive pair forms a valid jump
- No square can be repeated
- Sequence must be continuous (piece lands in new position after each capture)
- Intermediate squares calculated automatically for each jump

## Parsing Algorithm

### Step 1: Input Normalization

```python
input_string = user_input.strip()  # Remove leading/trailing whitespace
parts = input_string.split('-')     # Split by hyphen
```

**Example**:
```
Input: "  5 - 9  "
After split: ["5", "9"]
After parse: [5, 9]
```

### Step 2: Validation of Parts

```python
for part in parts:
    try:
        square = int(part.strip())
    except ValueError:
        raise error("Invalid square: not an integer")
    
    if not (1 <= square <= 32):
        raise error(f"Invalid square: {square}")
```

**Examples**:
```
"5-abc"    ✗ Error: "abc" is not an integer
"5-33"     ✗ Error: 33 is outside valid range
"5-9-5"    ✗ Error: 5 cannot be destination and later source (analyzed during move validation)
```

### Step 3: Move Type Detection

The system determines if a move is a regular move or capture:

```python
squares = [5, 9]
from_sq = squares[0]      # 5
to_sq = squares[-1]       # 9

if len(squares) == 2:
    # Single move or single capture
    if is_adjacent(from_sq, to_sq):
        is_capture = False
    elif is_jump(from_sq, to_sq):
        is_capture = True
    else:
        raise error("Invalid move distance")

elif len(squares) > 2:
    # Multi-capture sequence
    is_capture = True
    # Validate each consecutive pair
```

### Step 4: Captured Squares Extraction

For multi-captures, the system extracts intermediate squares:

```python
def extract_captured_squares(squares):
    captured = []
    for i in range(len(squares) - 1):
        from_sq = squares[i]
        to_sq = squares[i + 1]
        intermediate = get_intermediate_square(from_sq, to_sq)
        captured.append(intermediate)
    return captured
```

**Example**:
```
Input squares: [7, 14, 21, 29]

Jump 1: 7→14
  intermediate = (7 + 14) / 2 = 11 (calculated from coordinates)
  
Jump 2: 14→21
  intermediate = (14 + 21) / 2 = 18
  
Jump 3: 21→29
  intermediate = (21 + 29) / 2 = 25

Captured squares: [11, 18, 25]
```

## Coordinate System for Intermediate Calculation

### Board Layout

The checkers board is stored as (row, col) pairs:

```
Rows: 0-7 (from bottom to top)
Cols: 0-3 (within dark squares)

Mapping:
- Square 1-4: row 0, cols 0-3
- Square 5-8: row 1, cols 0-3
- Square 9-12: row 2, cols 0-3
- ...
- Square 29-32: row 7, cols 0-3
```

### Intermediate Square Formula

```python
def get_intermediate_square(from_sq, to_sq):
    (from_row, from_col) = get_coords(from_sq)
    (to_row, to_col) = get_coords(to_sq)
    
    # The intermediate square is exactly between the two
    inter_row = (from_row + to_row) // 2
    inter_col = (from_col + to_col) // 2
    
    return get_square_from_coords(inter_row, inter_col)
```

**Example**:
```
Square 7: (row=1, col=2)
Square 14: (row=2, col=1)
Intermediate: (row=1.5→1, col=1.5→1) = (1, 1)
             Which is square 6

Notation 7-14 captures at square 6
```

### Valid Jump Distances

For valid jumps, the difference between from and to must be:
- **Row difference**: exactly 1 (absolute)
- **Column difference**: exactly 1 (absolute)

```python
def is_valid_jump(from_sq, to_sq):
    (f_row, f_col) = get_coords(from_sq)
    (t_row, t_col) = get_coords(to_sq)
    
    row_diff = abs(f_row - t_row)
    col_diff = abs(f_col - t_col)
    
    return row_diff == 1 and col_diff == 1
```

## Move Object Representation

After parsing, the notation is converted to a Move object:

```python
@dataclass
class Move:
    from_square: int          # Starting square
    to_square: int            # Landing square
    captured_squares: List[int]  # Squares with captured pieces
    is_capture: bool          # True if capture move
    is_king_move: bool        # True if king moved backward
```

### Construction Examples

```python
# Regular move: "5-9"
Move(
    from_square=5,
    to_square=9,
    captured_squares=[],
    is_capture=False,
    is_king_move=False
)

# Single capture: "7-14"
Move(
    from_square=7,
    to_square=14,
    captured_squares=[11],  # Calculated from intermediate
    is_capture=True,
    is_king_move=False
)

# Multi-capture: "5-9-13-17"
Move(
    from_square=5,
    to_square=17,
    captured_squares=[6, 10, 14],  # Three captures
    is_capture=True,
    is_king_move=False
)
```

## Input Validation Examples

### Valid Inputs

```
"5-9"           ✓ Parses to: Move(5, 9, [], False, False)
"7-14"          ✓ Parses to: Move(7, 14, [11], True, False)
"7-14-21-29"    ✓ Parses to: Move(7, 29, [11, 18, 25], True, False)
"1-5"           ✓ Parses to: Move(1, 5, [], False, False)
"32-28"         ✓ Parses to: Move(32, 28, [], False, False)
```

### Invalid Inputs

```
"5"             ✗ Error: Too few squares (need at least 2)
"5-9-"          ✗ Error: Empty part after hyphen
"5-abc"         ✗ Error: "abc" is not an integer
"5-0"           ✗ Error: 0 is outside valid range (1-32)
"5-33"          ✗ Error: 33 is outside valid range (1-32)
"5-5"           ✗ Error: Same square as source (validated during move check)
"5-10"          ✗ Error: Not adjacent or valid jump (distance error)
"a-b"           ✗ Error: Non-integer squares
```

## Parser State Machine

The parsing follows a state machine pattern:

```
┌─────────────┐
│ Input       │
│ String      │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Normalize & Split   │
│ by '-'              │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Validate Each       │
│ Square (1-32)       │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Build Squares       │
│ List                │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────────────┐
│ Determine Move Type         │
│ (regular/capture/multi)     │
└──────┬──────────────────────┘
       │
       ▼
┌─────────────────────┐
│ Extract Captured    │
│ Squares for        │
│ Multi-Captures      │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ Return Move Object  │
└─────────────────────┘
```

## Notation Grammar

### Formal Grammar

```
MOVE        ::= SINGLE_MOVE | MULTI_MOVE
SINGLE_MOVE ::= SQUARE "-" SQUARE
MULTI_MOVE  ::= SQUARE ("-" SQUARE)+
SQUARE      ::= DIGIT+
DIGIT       ::= "0" | "1" | ... | "9"

Constraints:
- Each SQUARE must parse to integer 1-32
- SQUARE integers must be unique within move sequence
```

### Regex Pattern

A regular expression for validating move notation:

```regex
^(\d+)(-\d+)+$
```

This matches:
- One or more digits (first square)
- One or more groups of: hyphen followed by one or more digits
- Nothing before or after

**Examples**:
```
"5-9"         ✓ Matches
"7-14-21-29"  ✓ Matches
"5"           ✗ No hyphen
"5-"          ✗ Incomplete
"5-9-"        ✗ Trailing hyphen
"5--9"        ✗ Double hyphen
```

## Special Cases and Error Handling

### Case 1: User Types Extra Spaces

```python
Input: "  5  -  9  "
Normalized: "5-9"
Result: Valid move parsed
```

### Case 2: Trailing Zeros in Numbers

```python
Input: "05-09"
Parse: [5, 9]
Result: Valid (leading zeros ignored in integer parsing)
```

### Case 3: Negative Numbers

```python
Input: "-5-9"
Parse: Attempts to parse "-5"
Error: Invalid square number
```

### Case 4: Floating Point Numbers

```python
Input: "5.5-9"
Parse: Attempts to parse "5.5"
Error: Invalid square number (not integer)
```

### Case 5: Very Long Sequences

```python
Input: "1-5-9-13-17-21-25-29"
Parse: Valid if all consecutive jumps are possible
Result: Complex multi-capture
```

The system does not limit capture chain length—validity depends on actual board state.

## Implementation Details

### Python Code Location

- **Parser**: `move_validator.py :: MoveValidator.parse_move()`
- **Validator**: `move_validator.py :: MoveValidator.is_valid_move()`
- **Move Class**: `move_validator.py :: Move` (dataclass)

### Key Methods

```python
class MoveValidator:
    
    def parse_move(self, move_string: str) -> Move:
        """
        Parse move notation and return Move object.
        
        Raises ValueError if parsing fails.
        """
        # Implementation in move_validator.py
    
    def _get_captured_square(self, from_sq: int, to_sq: int) -> int:
        """
        Calculate intermediate square for a 2-square jump.
        """
        # Returns the square of piece to capture
    
    def _extract_captured_squares(self, squares: List[int]) -> List[int]:
        """
        Extract all intermediate squares from multi-jump sequence.
        """
        # Returns list of captured square numbers
```

## User Interface Flow

### Complete Flow with Error Handling

```
Game Displays Prompt:
  "RED player, enter your move (e.g., '3-5' or '7-14-21'): "

User Input:
  "7-14"

System:
  1. parse_move("7-14")
     → Returns Move(7, 14, [11], True, False)
  
  2. Validate move legality
     → Check piece at square 7
     → Check destination 14 is empty
     → Check mandatory capture rule
  
  3. Apply move if valid
     → Move piece
     → Remove captured piece at 11
     → Check for kinging
  
  4. Display result:
     "Move: 7→14 (captured piece at 11) ✓"
     
  5. Switch to next player

If Error:
  ❌ "Illegal move: <reason>"
  → Prompt user again
```

## Comparison with Other Notation Systems

### Standard Algebraic (Chess)

Chess uses: `e2-e4`, `Nf3`, `Qd1`
Checkers uses: `5-9`, `7-14`

**Differences**:
- Checkers: purely numeric, no piece symbols
- Checkers: simpler format (always "from-to")
- Checkers: multi-capture in single notation string

### Checkers Notation Variants

Different checkers variations use different notations:

| Variant | Notation | Example |
|---------|----------|---------|
| English Checkers (1-32 system) | from-to | 5-9, 7-14 |
| International (1-50 system) | from-to | 32-37, 40-35 |
| German/Polish | from-to | Similar format |
| Notation with moves | 1. 9-13 2. 21-17 | Includes turn numbers |

**This implementation**: English Checkers 1-32 system with simple from-to notation.

## Summary

The move notation system for Checkers Game 1420:

✓ Uses simple algebraic notation: "from-to"
✓ Supports single moves, captures, and multi-captures
✓ Automatically calculates intermediate captured squares
✓ Validates all input with comprehensive error checking
✓ Provides clear error messages for invalid input
✓ Parses into Move objects for internal processing
✓ Handles edge cases (spaces, leading zeros, etc.)
✓ Follows standard English checkers conventions

The notation is intuitive for players while providing a clean interface for the game engine.
