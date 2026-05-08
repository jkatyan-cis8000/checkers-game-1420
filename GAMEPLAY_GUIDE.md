# Checkers Game - Player's Gameplay Guide

Welcome to Checkers! This guide will help you understand the rules and master the game. Whether you're a beginner or an experienced player, this document covers everything you need to know.

## Quick Start

1. **Start the game**: Run `python checkers_game.py`
2. **Read the board**: Look at the 8x8 grid with numbered squares (1-32)
3. **Make your move**: Enter moves in notation like "5-9" or "7-14"
4. **Follow the rules**: Remember to capture when possible!

## Understanding the Board

### The Checkerboard

The game is played on an 8x8 board, but pieces only occupy dark squares. These 32 dark squares are numbered 1-32:

```
     0   1   2   3   4   5   6   7    (columns)
   +-+-+-+-+-+-+-+-+
 7 |29 |30 |31 |32 |  ← Row 8 (White's kinging zone)
 6 |21 |22 |23 |24 |  ← Row 7
 5 |13 |14 |15 |16 |  ← Row 6
 4 | 5 | 6 | 7 | 8 |  ← Row 5
 3 |(Light squares)  |  ← Row 4 (pieces cannot be here)
 2 |(Light squares)  |  ← Row 3 (pieces cannot be here)
 1 |(Light squares)  |  ← Row 2 (pieces cannot be here)
 0 | 1 | 2 | 3 | 4 |  ← Row 1 (Red's kinging zone)
   +-+-+-+-+-+-+-+-+
```

**Key Points**:
- Squares are numbered 1-32 (dark squares only)
- Light squares (white background) are not playable
- The middle four rows are initially empty
- Each player starts with 12 pieces

### Initial Setup

**Red Player** (moves first):
- Starts with 12 pieces on squares 1-12
- Moves toward row 8 (squares 29-32)
- Goal: Reach row 8 to become a king

**White Player**:
- Starts with 12 pieces on squares 21-32
- Moves toward row 1 (squares 1-4)
- Goal: Reach row 1 to become a king

**Empty** (middle of board):
- Squares 13-20 are initially empty
- This is where pieces meet and battles happen

## Piece Movement

### Your Pieces

You'll see these symbols on the board:

```
R   = Your red pawn
RK  = Your red king
W   = White pawn
WK  = White king
.   = Empty dark square
```

### How Regular Pieces Move

**Red Pawns** (R):
- Move **forward and diagonally** only
- Move one dark square at a time
- Example: From square 5 → square 9 (up and right)
- Cannot move backward

**White Pawns** (W):
- Move **forward and diagonally** only
- Move one dark square at a time
- Example: From square 25 → square 21 (down and left)
- Cannot move backward

### How Kings Move

**Kings** (RK or WK):
- Move **diagonally in any direction**
- Can move both forward AND backward
- Still move one square at a time
- More flexible than regular pieces

### Direction Examples

```
From square 6, you can move to:
- Square 10 (diagonal forward-right) ✓
- Square 9  (diagonal forward-left)  ✓
- Square 2  (diagonal backward-left, kings only)
- Square 1  (diagonal backward-right, kings only)

From square 6, you CANNOT move to:
- Square 5  (straight left)
- Square 7  (straight right)
- Square 1  (too far)
- Square 13 (non-diagonal)
```

## Capturing Pieces

### Basic Capture

When you can jump over an opponent's piece to an empty square beyond it:

1. **Jump over** the opponent's piece (move 2 squares diagonally)
2. **Remove** the captured piece from the board
3. Continue your turn if another capture is available

**Notation**: "7-14" means jump from square 7 to square 14

**Example**:
```
Before:  7=R(Red), 10=W(White), 14=empty
Move:    7-14 (Red jumps over White)
After:   7=empty, 10=empty, 14=R(Red), White is captured!
```

### Multi-Capture (Chain Jumps)

If your piece lands in a position where it can jump again, you **can continue** capturing:

**Notation**: "7-14-21" (first jump from 7 to 14, then from 14 to 21)

**Example Game Sequence**:
```
Starting position:
- Square 7: Your red piece
- Square 11: Opponent's white piece  
- Square 14: Empty
- Square 18: Opponent's white piece
- Square 22: Empty

Move: 7-14-22
1. Jump 7→14 (capture white at 11)
2. From 14, jump 14→22 (capture white at 18)
Final: Your piece at 22, opponent lost 2 pieces!
```

### Mandatory Capture Rule

**IMPORTANT**: If you can make a capture move, you MUST make one!

- You cannot skip a capture to make a non-capture move
- If multiple captures are available, you can choose which one
- If after jumping you can continue jumping, you may continue or stop

**Error Message**: "You must capture if a capture is available!"

## Moving Up Through the Board

### Getting a King

When your piece reaches the opposite end of the board:

**Red pieces**: Reaching row 8 (squares 29, 30, 31, or 32) become kings
**White pieces**: Reaching row 1 (squares 1, 2, 3, or 4) become kings

Once promoted, your piece:
- Changes to a king (R→RK, W→WK)
- Can move backward as well as forward
- Gains more movement options

**Note**: A piece reaching the king row is immediately promoted. You don't need to confirm or do anything special.

## Winning the Game

You win when your opponent:

1. **Has no pieces left** (you've captured all 12)
2. **Has no legal moves** (all remaining pieces are blocked)

Game end announcement:
```
🎉 RED WINS! 🎉
```

## How to Enter Moves

### Move Notation Format

All moves use the format: **"from-to"** where:
- `from` = the square your piece is currently on
- `to` = the square you're moving to
- Separated by a hyphen (-)

### Examples

#### Simple Moves
```
"5-9"    = Move from square 5 to square 9
"13-17"  = Move from square 13 to square 17
"31-26"  = Move from square 31 to square 26
```

#### Capturing Moves
```
"7-14"   = Jump from 7 to 14 (capture piece in between)
"10-6"   = Jump backward from 10 to 6 (king capturing)
```

#### Multi-Jump Moves
```
"7-14-21"      = Jump from 7 to 14, then 14 to 21
"5-9-13-17"    = Chain of 3 jumps
"1-5-10-14-18" = Chain of 4 jumps
```

### How to Input a Move

When the game prompts:
```
RED player, enter your move (e.g., '3-5' or '7-14-21'): 
```

Type your move and press Enter:
```
9-13 [ENTER]
```

That's it! The game will validate your move and display the result.

## Common Mistakes and How to Fix Them

### Error: "Invalid move format"
**Problem**: Your move notation is wrong
```
❌ 9 13     (missing hyphen)
❌ 9-13-    (extra hyphen)
❌ a-b      (letters instead of numbers)
```
**Fix**: Use format "from-to", like "9-13"

### Error: "You don't have a piece at square X"
**Problem**: You tried to move from a square that doesn't have your piece
```
RED turn:  ❌ 21-17  (21 has White's piece, not Red's)
```
**Fix**: Check whose turn it is and pick a square with your piece

### Error: "Illegal move: You must capture if a capture is available!"
**Problem**: You made a non-capture move when you could capture
```
Your pieces can jump opponent's pieces, but you moved normally instead
```
**Fix**: Look for opponent pieces you can jump over and make a capture move

### Error: "Squares X and Y are not adjacent or a valid jump"
**Problem**: The two squares aren't valid checkers moves
```
❌ 5-10    (too far apart)
❌ 5-7     (not diagonal)
```
**Fix**: Move to adjacent diagonal squares, or jump exactly 2 squares

### Error: "Invalid square: X"
**Problem**: You entered a square number outside 1-32
```
❌ 5-40    (40 is not valid)
❌ 0-5     (0 is not valid)
```
**Fix**: Use only squares 1-32

## Game Commands

While playing, you can type commands instead of moves:

```
help   → Display rules and instructions
reset  → Start a new game
exit   → Quit the game
quit   → Quit the game
```

### Example
```
RED player, enter your move (e.g., '3-5' or '7-14-21'): help
[Game displays rules]
```

## Game Status Information

After each move, the game shows:

```
Current turn: RED
Red pieces: 11 | White pieces: 10
```

This tells you:
- **Current turn**: Whose turn it is (RED or WHITE)
- **Piece counts**: How many pieces each player has left

As the game progresses, these numbers decrease as pieces are captured.

## Strategy Tips

### For Beginners

1. **Protect your back row**: Your pieces on squares 1-4 (Red) or 29-32 (White) are safe from backward captures

2. **Move toward the middle**: Getting pieces past the initial formation opens up more moves

3. **Look for captures**: Capturing is often a strong move and mandatory if available

4. **Get a king**: Promoting to a king gives you much more flexibility

5. **Don't rush**: Take time to look at the board before making moves

### Intermediate Tactics

1. **Control the center**: Pieces in the middle rows control more squares

2. **Trap opponent pieces**: Position your pieces to block opponent movement

3. **Multi-jump opportunities**: Set up positions where your piece can make multiple captures

4. **King trade-offs**: Sometimes sacrificing a piece to get a king is worth it

5. **Endgame awareness**: With few pieces left, kings become very powerful

## Practice Games

Here are some scenarios to practice:

### Scenario 1: Simple Capture
```
Red piece at 9
White piece at 13
Empty at 17

Move: 9-13-17 (or 9-17 if you notice the two-jump sequence)
Result: Capture both opponent pieces!
```

### Scenario 2: Forced Capture Rule
```
Your red pieces can:
- Move from 5 to 9 (simple move)
- Jump from 6 to 10 (capture move)

What you must do: Make the capture move 6-10!
```

### Scenario 3: Getting a King
```
Your red piece on 26
Empty path to 29, 30, 31, or 32

Move: 26-30
Result: Your piece becomes a king (RK) and can now move backward!
```

## Troubleshooting During Gameplay

### The game doesn't accept my move
- Check the notation format is "from-to"
- Verify the square numbers are 1-32
- Make sure it's your turn
- Confirm your piece is at the "from" square

### I can't find any legal moves
- Check if the mandatory capture rule applies
- Look for opponent pieces adjacent to your pieces (diagonal jumps)
- If truly stuck with no captures, your opponent wins!

### I want to undo a move
- The game doesn't support undo
- Use the `reset` command to start a new game

## Keyboard Tips

- **Tab Completion**: Some terminals support autocomplete (try typing partial moves)
- **History**: Use arrow keys (Up/Down) to repeat previous commands/moves
- **Ctrl+C**: Press Ctrl+C to exit immediately

## Frequently Asked Questions

**Q: Can I move forward and backward in one move?**
A: No. Each move is from one square to one other square. Only kings can move backward.

**Q: What if both players have only kings left?**
A: The game continues normally. Kings can move freely in all directions.

**Q: Can a piece jump the same opponent twice in one move?**
A: No. Each opponent piece can only be captured once per turn. After capturing, the piece lands somewhere else for its next potential capture.

**Q: What happens if my piece reaches the king row?**
A: Automatic promotion! Your piece becomes a king immediately.

**Q: Is there a turn time limit?**
A: No. Take as long as you need to decide your move.

**Q: Can I win by blocking all opponent moves?**
A: Yes! If your opponent has no legal moves (because all pieces are blocked or captured), you win.

## Summary

- **Goal**: Remove all opponent pieces or leave them with no moves
- **Red moves first**: Red pieces start at the top (squares 1-12)
- **Move format**: "from-to", like "9-13"
- **Capture when possible**: Mandatory capture rule
- **Reach the far end**: Get promoted to king
- **King's advantage**: Kings can move backward
- **Win conditions**: Opponent has no pieces or no legal moves

Enjoy the game! Have fun!
