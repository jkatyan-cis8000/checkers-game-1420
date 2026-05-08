"""
Game Engine module for the Checkers game.

This module provides the GameEngine class that manages game state, enforces rules,
applies moves, handles captures and kinging, and detects game end conditions.
"""

from board import Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING


class GameEngine:
    """
    Manages the state and logic of a checkers game.
    
    Responsibilities:
    - Track current board state
    - Manage player turns (RED vs WHITE)
    - Apply moves to the board (position updates, capture handling)
    - Enforce kinging rules (promote pieces to kings)
    - Detect game end conditions
    - Enforce forced capture rules
    - Provide game status information
    """
    
    # Player constants
    PLAYER_RED = 1
    PLAYER_WHITE = 2
    
    # Status constants
    STATUS_ONGOING = "ongoing"
    STATUS_RED_WINS = "red_wins"
    STATUS_WHITE_WINS = "white_wins"
    
    # Mapping from player constant to piece types
    PLAYER_TO_PIECE = {
        PLAYER_RED: RED,
        PLAYER_WHITE: WHITE
    }
    
    PLAYER_TO_KING = {
        PLAYER_RED: RED_KING,
        PLAYER_WHITE: WHITE_KING
    }
    
    # Rows where pieces are kinged (1-8 from top to bottom)
    # With WHITE at bottom (rows 0-2) and RED at top (rows 5-7):
    # RED pieces get kinged when reaching row 1 (bottom, moving down)
    # WHITE pieces get kinged when reaching row 8 (top, moving up)
    RED_KINGING_ROW = 1
    WHITE_KINGING_ROW = 8
    
    def __init__(self, board):
        """
        Initialize the game engine with a board.
        
        Args:
            board: A Board instance with the game state
        """
        self.board = board
        self.current_player = self.PLAYER_RED
        self.status = self.STATUS_ONGOING
    
    def get_current_player(self):
        """
        Get the player whose turn it is.
        
        Returns:
            PLAYER_RED (1) or PLAYER_WHITE (2)
        """
        return self.current_player
    
    def switch_player(self):
        """Alternate the current player between RED and WHITE."""
        if self.current_player == self.PLAYER_RED:
            self.current_player = self.PLAYER_WHITE
        else:
            self.current_player = self.PLAYER_RED
    
    def _get_row_from_square(self, square):
        """
        Get the row number (1-8) from a square number (1-32).
        
        The board is numbered in rows:
        Row 1: squares 1-4
        Row 2: squares 5-8
        Row 3: squares 9-12
        Row 4: squares 13-16
        Row 5: squares 17-20
        Row 6: squares 21-24
        Row 7: squares 25-28
        Row 8: squares 29-32
        
        Args:
            square: Square number (1-32)
        
        Returns:
            Row number (1-8)
        """
        return (square - 1) // 4 + 1
    
    def _should_be_kinged(self, square, player):
        """
        Check if a piece should be promoted to king at the given square.
        
        Args:
            square: Square number (1-32)
            player: Player constant (PLAYER_RED or PLAYER_WHITE)
        
        Returns:
            True if the piece should be kinged, False otherwise
        """
        row = self._get_row_from_square(square)
        
        if player == self.PLAYER_RED:
            return row == self.RED_KINGING_ROW
        elif player == self.PLAYER_WHITE:
            return row == self.WHITE_KINGING_ROW
        
        return False
    
    def make_king(self, square):
        """
        Promote a piece to a king at the specified square.
        
        Args:
            square: Square number (1-32) where the piece to promote is located
        
        Raises:
            ValueError: If the square is empty or already contains a king
        """
        piece = self.board.get_piece(square)
        
        if piece == RED:
            self.board.set_piece(square, RED_KING)
        elif piece == WHITE:
            self.board.set_piece(square, WHITE_KING)
        elif piece in (RED_KING, WHITE_KING):
            raise ValueError(f"Piece at square {square} is already a king")
        else:
            raise ValueError(f"Cannot promote empty square {square}")
    
    def apply_move(self, move):
        """
        Apply a move to the board, handling piece movement and captures.
        
        This method:
        1. Moves the piece from source to destination
        2. Removes captured pieces
        3. Checks for kinging and promotes if necessary
        4. Updates game status if needed
        
        Args:
            move: A Move object with from_square, to_square, and captured_squares
                 Expected to have:
                 - from_square: source square (1-32)
                 - to_square: destination square (1-32)
                 - captured_squares: list of squares with captured pieces (may be empty)
        
        Raises:
            ValueError: If move cannot be applied (e.g., source is empty)
        """
        from_square = move.from_square
        to_square = move.to_square
        captured_squares = move.captured_squares
        
        # Get the piece being moved
        piece = self.board.get_piece(from_square)
        if piece == EMPTY:
            raise ValueError(f"Cannot move from empty square {from_square}")
        
        # Move the piece
        self.board.set_piece(from_square, EMPTY)
        self.board.set_piece(to_square, piece)
        
        # Remove captured pieces
        for captured_square in captured_squares:
            self.board.clear_piece(captured_square)
        
        # Check for kinging
        if piece in (RED, WHITE):  # Only regular pieces can be kinged
            if self._should_be_kinged(to_square, self.current_player):
                self.make_king(to_square)
    
    def remove_captured_pieces(self, move):
        """
        Remove pieces that were captured in a move.
        
        This is an alias for apply_move's capture handling, provided for API compatibility.
        
        Args:
            move: A Move object with captured_squares list
        """
        for captured_square in move.captured_squares:
            self.board.clear_piece(captured_square)
    
    def get_piece_count(self, player):
        """
        Get the number of pieces (pawns and kings combined) for a player.
        
        Args:
            player: Player constant (PLAYER_RED or PLAYER_WHITE)
        
        Returns:
            Number of pieces the player has
        
        Raises:
            ValueError: If player is invalid
        """
        if player == self.PLAYER_RED:
            return self.board.count_player_pieces(RED)
        elif player == self.PLAYER_WHITE:
            return self.board.count_player_pieces(WHITE)
        else:
            raise ValueError(f"Invalid player: {player}")
    
    def get_available_pieces_count(self, player):
        """
        Get the number of available pieces for a player.
        
        Alias for get_piece_count() for API compatibility.
        
        Args:
            player: Player constant (PLAYER_RED or PLAYER_WHITE)
        
        Returns:
            Number of pieces the player has
        """
        return self.get_piece_count(player)
    
    def is_game_over(self):
        """
        Check if the game is over (a player has lost).
        
        A player loses if:
        1. They have no pieces left, OR
        2. They have no legal moves available
        
        Returns:
            True if game is over, False if still ongoing
        """
        # Check if current player has any pieces
        pieces_count = self.get_piece_count(self.current_player)
        if pieces_count == 0:
            return True
        
        # Note: Checking for no legal moves requires MoveValidator
        # which should be implemented separately. For now, we check piece count.
        # The game coordinator (checkers_game.py) will use MoveValidator to fully
        # implement this check.
        return False
    
    def get_status(self):
        """
        Get the current game status.
        
        Returns:
            "ongoing", "red_wins", or "white_wins"
        """
        # If game is over, determine the winner
        if self.is_game_over():
            if self.current_player == self.PLAYER_RED:
                self.status = self.STATUS_WHITE_WINS
            else:
                self.status = self.STATUS_RED_WINS
        else:
            self.status = self.STATUS_ONGOING
        
        return self.status
    
    def get_legal_moves(self, move_validator):
        """
        Get all legal moves available to the current player.
        
        This method requires a MoveValidator instance to determine which moves
        are actually legal based on the current board state and player pieces.
        
        Collects both regular moves and capture moves for the current player.
        
        Args:
            move_validator: A MoveValidator instance with get_available_moves() and get_all_captures() methods
        
        Returns:
            List of Move objects representing all legal moves for current player
        """
        legal_moves = []
        
        piece_type = self.PLAYER_TO_PIECE[self.current_player]
        king_type = self.PLAYER_TO_KING[self.current_player]
        
        # Iterate through all squares and find pieces belonging to current player
        for square in range(1, 33):
            piece = self.board.get_piece(square)
            
            # Check if square contains a piece owned by current player
            if piece in (piece_type, king_type):
                # Get available non-capture moves from this piece
                try:
                    moves_from_square = move_validator.get_available_moves(square, piece)
                    legal_moves.extend(moves_from_square)
                except Exception:
                    # If validator throws an exception, skip this square
                    pass
        
        # Also include all capture moves available for the current player pieces
        try:
            # Get captures for regular pieces
            captures = move_validator.get_all_captures(piece_type)
            legal_moves.extend(captures)
            
            # Get captures for kings
            captures_kings = move_validator.get_all_captures(king_type)
            legal_moves.extend(captures_kings)
        except Exception:
            # If validator not ready, continue with regular moves only
            pass
        
        return legal_moves
    
    def reset_game(self):
        """Reset the game to the initial state."""
        self.board.reset_board()
        self.current_player = self.PLAYER_RED
        self.status = self.STATUS_ONGOING
    
    def has_forced_captures(self, move_validator, player=None):
        """
        Check if a player is forced to make a capture move.
        
        In checkers, if a player has any capture moves available, they must take one.
        This method checks if such captures exist for either regular pieces or kings.
        
        Args:
            move_validator: A MoveValidator instance with get_all_captures() method
            player: Player to check (defaults to current player)
        
        Returns:
            True if player must capture, False otherwise
        """
        if player is None:
            player = self.current_player
        
        piece_type = self.PLAYER_TO_PIECE[player]
        king_type = self.PLAYER_TO_KING[player]
        
        try:
            # Check if validator detects available captures for regular pieces
            captures = move_validator.get_all_captures(piece_type)
            if len(captures) > 0:
                return True
            
            # Check if validator detects available captures for kings
            captures_kings = move_validator.get_all_captures(king_type)
            if len(captures_kings) > 0:
                return True
            
            return False
        except Exception:
            # If validator not ready, assume no forced captures
            return False
    
    def get_captured_pieces_count(self, player):
        """
        Get the number of captured pieces for a player (pieces removed from board).
        
        This is calculated as the initial count (12) minus current count.
        
        Args:
            player: Player constant (PLAYER_RED or PLAYER_WHITE)
        
        Returns:
            Number of pieces the player has lost
        """
        current_count = self.get_piece_count(player)
        initial_count = 12  # Standard checkers setup
        return max(0, initial_count - current_count)
    
    def get_game_info(self):
        """
        Get comprehensive information about the current game state.
        
        Returns:
            Dictionary with:
            - current_player: PLAYER_RED or PLAYER_WHITE
            - status: "ongoing", "red_wins", or "white_wins"
            - red_pieces: count of red pieces
            - white_pieces: count of white pieces
            - red_captured: count of red pieces captured
            - white_captured: count of white pieces captured
        """
        return {
            'current_player': self.current_player,
            'status': self.get_status(),
            'red_pieces': self.get_piece_count(self.PLAYER_RED),
            'white_pieces': self.get_piece_count(self.PLAYER_WHITE),
            'red_captured': self.get_captured_pieces_count(self.PLAYER_RED),
            'white_captured': self.get_captured_pieces_count(self.PLAYER_WHITE),
        }
