"""
Display module for Checkers game.

Handles rendering the game board, piece positions, game status, and messages
to the player in a clear, readable text format.

Uses standard checkers numbering (1-32 for dark squares only) and clear
piece symbols (R=red, W=white, K=king suffix).
"""

# Piece type constants (must match board.py)
EMPTY = 0
RED = 1
RED_KING = 2
WHITE = 3
WHITE_KING = 4

# Player constants (must match game_engine.py)
PLAYER_RED = 1
PLAYER_WHITE = 2


def get_square_position(square_num):
    """
    Convert checkers square number (1-32) to board row and column.
    
    Checkers numbering:
    - Squares numbered 1-32 on dark squares only
    - Board layout (8x8):
      Row 1: squares 1-4   (dark at cols 1,3,5,7)
      Row 2: squares 5-8   (dark at cols 2,4,6,8)
      Row 3: squares 9-12  (dark at cols 1,3,5,7)
      ...
      Row 8: squares 29-32 (dark at cols 2,4,6,8)
    
    Args:
        square_num: Square number 1-32
        
    Returns:
        Tuple of (row, col) for board display (0-indexed)
    """
    if not (1 <= square_num <= 32):
        raise ValueError(f"Square number must be 1-32, got {square_num}")
    
    # Calculate which group of 4 this square is in (0-7)
    group = (square_num - 1) // 4
    position_in_group = (square_num - 1) % 4
    
    row = group  # Row index 0-7
    
    # Column depends on whether row is even or odd
    # Even rows (0,2,4,6): dark squares at cols 0,2,4,6
    # Odd rows (1,3,5,7): dark squares at cols 1,3,5,7
    if row % 2 == 0:
        col = position_in_group * 2
    else:
        col = position_in_group * 2 + 1
    
    return row, col


def get_piece_symbol(piece_type):
    """
    Get display symbol for a piece.
    
    Args:
        piece_type: Piece constant (EMPTY, RED, RED_KING, WHITE, WHITE_KING)
        
    Returns:
        String symbol: '.', 'R', 'RK', 'W', 'WK'
    """
    if piece_type == EMPTY:
        return '.'
    elif piece_type == RED:
        return 'R'
    elif piece_type == RED_KING:
        return 'RK'
    elif piece_type == WHITE:
        return 'W'
    elif piece_type == WHITE_KING:
        return 'WK'
    else:
        return '?'  # Unknown piece


def render_board(board):
    """
    Render the checkers board to a formatted string.
    
    Shows:
    - 8x8 board grid with square numbers and pieces
    - Square numbers (1-32) for dark squares only
    - Piece symbols: R (red), W (white), K suffix for kings
    - Empty dark squares marked with dots
    - Light squares shown as spaces
    
    Args:
        board: Board object with get_piece(square) and get_board_state() methods
        
    Returns:
        Formatted string representation of the board
    """
    lines = []
    lines.append("     0   1   2   3   4   5   6   7    (columns)")
    lines.append("   " + "+" + "-"*3 + "+"*8)
    
    square_num = 1
    
    for row in range(8):
        row_str = f" {row} |"
        
        for col in range(8):
            # Check if this is a dark square
            is_dark_square = (row + col) % 2 == 0
            
            if is_dark_square:
                # Get piece at this square
                piece = board.get_piece(square_num)
                symbol = get_piece_symbol(piece)
                
                # Format: pad symbol to 3 chars right-aligned
                if symbol == '.':
                    row_str += f" {symbol} |"
                elif len(symbol) == 1:
                    row_str += f" {symbol} |"
                else:  # len(symbol) == 2 (like 'RK', 'WK')
                    row_str += f"{symbol} |"
                
                square_num += 1
            else:
                # Light square
                row_str += "   |"
        
        lines.append(row_str)
        lines.append("   " + "+" + "-"*3 + "+"*8)
    
    lines.append("     0   1   2   3   4   5   6   7    (columns)")
    lines.append("")
    
    return "\n".join(lines)


def show_board(board):
    """
    Print the board to console.
    
    Args:
        board: Board object
    """
    print(render_board(board))


def show_game_status(engine):
    """
    Display current game status: whose turn and game state.
    
    Args:
        engine: GameEngine object with current_player and status
    """
    current_player = engine.get_current_player()
    status = engine.get_status()
    
    # Display whose turn
    if current_player == PLAYER_RED:
        print("Current turn: RED")
    else:
        print("Current turn: WHITE")
    
    # Display game status
    if status == "ongoing":
        print("Game status: Ongoing")
    elif status == "red_wins":
        print("Game status: RED WINS!")
    elif status == "white_wins":
        print("Game status: WHITE WINS!")
    else:
        print(f"Game status: {status}")
    
    # Display piece counts
    red_pieces = engine.get_available_pieces_count(PLAYER_RED)
    white_pieces = engine.get_available_pieces_count(PLAYER_WHITE)
    print(f"Red pieces: {red_pieces} | White pieces: {white_pieces}")
    print()


def show_message(message):
    """
    Display a message to the player.
    
    Args:
        message: String message to display
    """
    print(message)


def show_move_result(move, is_capture=False, is_king=False):
    """
    Display the result of a move.
    
    Shows messages like:
    - "Move: 3 → 5"
    - "Capture! 3 → 5 (captured piece at 9)"
    - "King created at 28!"
    
    Args:
        move: Move object with from_square, to_square, captured_squares
        is_capture: Boolean if move was a capture
        is_king: Boolean if a piece was promoted to king
    """
    from_square = move.from_square
    to_square = move.to_square
    
    if is_capture and move.captured_squares:
        captured_str = ", ".join(str(s) for s in move.captured_squares)
        print(f"Capture! {from_square} → {to_square} (captured at: {captured_str})")
    else:
        print(f"Move: {from_square} → {to_square}")
    
    if is_king:
        print(f"King created at square {to_square}!")


def show_prompt(player):
    """
    Show move input prompt for current player.
    
    Args:
        player: Player constant (PLAYER_RED or PLAYER_WHITE)
        
    Returns:
        None (prints prompt)
    """
    if player == PLAYER_RED:
        player_name = "RED"
    else:
        player_name = "WHITE"
    
    print(f"{player_name} player, enter your move (e.g., '3-5' or '7-14-21'): ", end="")


def show_illegal_move(message):
    """
    Display an illegal move error message.
    
    Args:
        message: Error message describing why move is illegal
    """
    print(f"❌ Illegal move: {message}")


def show_invalid_input(message):
    """
    Display an invalid input error message.
    
    Args:
        message: Error message describing input problem
    """
    print(f"❌ Invalid input: {message}")


def show_game_over(winner):
    """
    Display game over message with winner.
    
    Args:
        winner: Player constant (PLAYER_RED, PLAYER_WHITE) or None for tie
    """
    print("\n" + "="*40)
    if winner == PLAYER_RED:
        print("GAME OVER! RED WINS!")
    elif winner == PLAYER_WHITE:
        print("GAME OVER! WHITE WINS!")
    else:
        print("GAME OVER! GAME TIED!")
    print("="*40 + "\n")


def show_game_start():
    """Display game start message."""
    print("\n" + "="*40)
    print("Welcome to CHECKERS!")
    print("="*40)
    print("Red pieces start at top (squares 1-12)")
    print("White pieces start at bottom (squares 21-32)")
    print("\nMove notation: from-to (e.g., '3-5')")
    print("Multi-jump: chain notation (e.g., '7-14-21')")
    print("="*40 + "\n")


def show_help():
    """Display help information."""
    print("\n--- HELP ---")
    print("Checkers Rules:")
    print("- Regular pieces move one square diagonally FORWARD")
    print("- Kings can move diagonally FORWARD or BACKWARD")
    print("- Capture by jumping over opponent piece (removes it)")
    print("- Chain captures: continue jumping if available")
    print("- Promote to King when reaching opposite end")
    print("- Win by eliminating opponent or blocking all moves")
    print("\nMove Format: Enter 'from-to' using square numbers 1-32")
    print("Example: '3-5' or multi-jump '7-14-21'")
    print("Type 'help' for this message, 'quit' to exit")
    print("---\n")
