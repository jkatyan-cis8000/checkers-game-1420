"""
Board module for the Checkers game.

This module provides the Board class that represents and manages an 8x8 checkers board
using standard checkers numbering (squares 1-32 on dark squares only).
"""

from copy import deepcopy


# Piece type constants
EMPTY = 0
RED = 1
RED_KING = 2
WHITE = 3
WHITE_KING = 4


class Board:
    """
    Represents an 8x8 checkers board with standard numbering.
    
    The board uses algebraic notation where squares are numbered 1-32,
    representing only the dark squares of an 8x8 checkerboard:
    
    Row 8: 29  30  31  32   (TOP)
    Row 7: 21  22  23  24
    Row 6: 13  14  15  16
    Row 5: 5   6   7   8
    Row 4: (white squares - skipped)
    Row 3: (white squares - skipped)
    Row 2: (white squares - skipped)
    Row 1: 1   2   3   4    (BOTTOM)
    
    Initial setup:
    - White pieces: squares 1-12 (bottom portion, rows 0-2)
    - Red pieces: squares 21-32 (top portion, rows 5-7)
    - Empty squares: 13-20 (middle, allows initial moves)
    
    Pieces are represented as integers:
    - 0: Empty square
    - 1: Red piece (pawn)
    - 2: Red king
    - 3: White piece (pawn)
    - 4: White king
    """
    
    def __init__(self):
        """Initialize the board with standard starting position."""
        # Board state: list of 32 elements (indices 0-31 represent squares 1-32)
        self.squares = [EMPTY] * 32
        self.reset_board()
    
    def reset_board(self):
        """
        Reset the board to the standard starting position.
        
        White pieces on squares 1-12 (bottom of board, rows 0-2).
        Red pieces on squares 21-32 (top of board, rows 5-7).
        Squares 13-20 are empty (middle of board for initial moves).
        """
        self.squares = [EMPTY] * 32
        
        # Place white pieces on squares 1-12 (bottom)
        for square in range(1, 13):
            self.squares[square - 1] = WHITE
        
        # Squares 13-20 remain empty (middle section for initial moves)
        
        # Place red pieces on squares 21-32 (top)
        for square in range(21, 33):
            self.squares[square - 1] = RED
    
    def get_piece(self, square):
        """
        Get the piece at the specified square.
        
        Args:
            square: Square number (1-32)
        
        Returns:
            Piece type constant: EMPTY, RED, RED_KING, WHITE, or WHITE_KING
        
        Raises:
            ValueError: If square is not in valid range (1-32)
        """
        if not self.is_valid_square(square):
            raise ValueError(f"Invalid square: {square}. Must be between 1 and 32.")
        return self.squares[square - 1]
    
    def set_piece(self, square, piece):
        """
        Place a piece on the specified square.
        
        Args:
            square: Square number (1-32)
            piece: Piece type constant (EMPTY, RED, RED_KING, WHITE, WHITE_KING)
        
        Raises:
            ValueError: If square is invalid or piece type is invalid
        """
        if not self.is_valid_square(square):
            raise ValueError(f"Invalid square: {square}. Must be between 1 and 32.")
        
        if piece not in (EMPTY, RED, RED_KING, WHITE, WHITE_KING):
            raise ValueError(f"Invalid piece type: {piece}")
        
        self.squares[square - 1] = piece
    
    def clear_piece(self, square):
        """
        Remove a piece from the specified square (set it to EMPTY).
        
        Args:
            square: Square number (1-32)
        
        Raises:
            ValueError: If square is invalid
        """
        self.set_piece(square, EMPTY)
    
    def clear_board(self):
        """Clear all pieces from the board."""
        self.squares = [EMPTY] * 32
    
    def get_board_state(self):
        """
        Return the current board state as a list.
        
        Returns:
            List of 32 integers representing piece types at each square (1-32).
            Index 0 corresponds to square 1, index 31 to square 32.
        """
        return self.squares.copy()
    
    def is_valid_square(self, square):
        """
        Check if a square number is valid (within 1-32 range).
        
        Args:
            square: Square number to validate
        
        Returns:
            True if square is in range 1-32, False otherwise
        """
        return isinstance(square, int) and 1 <= square <= 32
    
    def count_pieces(self, piece_type):
        """
        Count the number of pieces of a specific type on the board.
        
        Args:
            piece_type: Piece type constant (e.g., RED, WHITE, RED_KING, WHITE_KING)
        
        Returns:
            Number of pieces of the specified type
        
        Raises:
            ValueError: If piece_type is invalid
        """
        if piece_type not in (EMPTY, RED, RED_KING, WHITE, WHITE_KING):
            raise ValueError(f"Invalid piece type: {piece_type}")
        
        return self.squares.count(piece_type)
    
    def count_player_pieces(self, player):
        """
        Count total pieces (pawns and kings) for a player.
        
        Args:
            player: Player constant (RED=1, WHITE=3)
        
        Returns:
            Total number of pieces for the player
        
        Raises:
            ValueError: If player is invalid
        """
        if player == RED:
            return self.count_pieces(RED) + self.count_pieces(RED_KING)
        elif player == WHITE:
            return self.count_pieces(WHITE) + self.count_pieces(WHITE_KING)
        else:
            raise ValueError(f"Invalid player: {player}")
    
    def copy(self):
        """
        Create a deep copy of the board.
        
        Returns:
            A new Board instance with the same piece configuration
        """
        new_board = Board()
        new_board.squares = deepcopy(self.squares)
        return new_board
    
    def __repr__(self):
        """Return a string representation of the board for debugging."""
        lines = ["Board state:"]
        for square in range(1, 33):
            piece = self.get_piece(square)
            piece_str = {
                EMPTY: ".",
                RED: "R",
                RED_KING: "K",
                WHITE: "W",
                WHITE_KING: "Q"
            }[piece]
            lines.append(f"Square {square:2d}: {piece_str}")
        return "\n".join(lines)
