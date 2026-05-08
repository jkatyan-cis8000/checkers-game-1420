"""
Move validator module for the Checkers game.

This module provides:
- Move class: represents a parsed move with source, destination, captures
- MoveValidator class: parses move notation and validates move legality
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple
from board import Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING


@dataclass
class Move:
    """
    Represents a single move in checkers.
    
    Attributes:
        from_square: Source square (1-32)
        to_square: Destination square (1-32)
        captured_squares: List of squares of captured pieces (empty for non-captures)
        is_capture: True if this move involves capturing an opponent piece
        is_king_move: True if the moving piece is moving backward (king only)
    """
    from_square: int
    to_square: int
    captured_squares: List[int]
    is_capture: bool
    is_king_move: bool
    
    def __repr__(self):
        """Return string representation of the move."""
        if self.is_capture:
            return f"Move({self.from_square} captures {self.captured_squares} -> {self.to_square})"
        else:
            return f"Move({self.from_square} -> {self.to_square})"


class MoveValidator:
    """
    Validates moves in checkers and parses algebraic notation.
    
    Move notation:
    - Regular move: "3-5" (from square 3 to square 5)
    - Single capture: "7-14" (from 7 to 14, capturing piece at intermediate square)
    - Multi-capture: "7-14-21" (chain of jumps)
    
    The validator checks:
    - Source square has a piece belonging to the current player
    - Destination square is empty
    - Direction is valid (forward for regular pieces, any diagonal for kings)
    - Captures jump over exactly one opponent piece
    
    Board Layout (1-32 numbering on 8x8 board):
        Row 7: squares 29-32 (WHITE pieces)
        Row 6: squares 25-28 (WHITE pieces)
        Row 5: squares 21-24 (WHITE pieces)
        Row 4: squares 17-20 (empty)
        Row 3: squares 13-16 (empty)
        Row 2: squares 9-12 (RED pieces)
        Row 1: squares 5-8 (RED pieces)
        Row 0: squares 1-4 (RED pieces)
        
    Coordinate System:
    - Each square maps to (row, col) on 8x8 board where both are 0-7
    - Only dark squares are numbered (where (row+col) is even)
    - Row 0: squares 1-4 at cols 0,2,4,6
    - Row 1: squares 5-8 at cols 1,3,5,7
    - Row 2: squares 9-12 at cols 0,2,4,6
    - etc (alternating pattern)
    """
    
    def __init__(self, board: Board):
        """
        Initialize the move validator with a board.
        
        Args:
            board: Board instance to validate moves against
        """
        self.board = board
        # Pre-build reverse coordinate map for efficient lookup
        self._coords_to_square = self._build_coords_to_square()
    
    @staticmethod
    def _square_to_coords(square: int) -> Tuple[int, int]:
        """
        Convert square number (1-32) to (row, col) on 8x8 board.
        
        Args:
            square: Square number 1-32
            
        Returns:
            (row, col) tuple where both are 0-7
        """
        square_idx = square - 1
        group = square_idx // 4  # Which row (0-7)
        pos_in_row = square_idx % 4  # Position 0-3 in that row
        
        if group % 2 == 0:  # Even row (0, 2, 4, 6)
            col = pos_in_row * 2  # Cols 0, 2, 4, 6
        else:  # Odd row (1, 3, 5, 7)
            col = pos_in_row * 2 + 1  # Cols 1, 3, 5, 7
        
        return (group, col)
    
    def _build_coords_to_square(self) -> dict:
        """Build a reverse mapping from (row, col) to square number."""
        coords_map = {}
        for square in range(1, 33):
            coords = self._square_to_coords(square)
            coords_map[coords] = square
        return coords_map
    
    def _coords_to_square_lookup(self, row: int, col: int) -> Optional[int]:
        """Get square number from (row, col) coordinates (lookup version)."""
        if row < 0 or row > 7 or col < 0 or col > 7:
            return None
        return self._coords_to_square.get((row, col))
    
    def _get_adjacent_squares(self, square: int) -> List[Tuple[int, int, int]]:
        """
        Get all diagonally adjacent squares.
        
        Returns:
            List of tuples (neighbor_square, delta_row, delta_col)
        """
        coords = self._square_to_coords(square)
        row, col = coords
        neighbors = []
        
        for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
            new_row, new_col = row + dr, col + dc
            neighbor_sq = self._coords_to_square_lookup(new_row, new_col)
            if neighbor_sq is not None:
                neighbors.append((neighbor_sq, dr, dc))
        
        return neighbors
    
    def parse_move(self, move_string: str) -> Move:
        """
        Parse a move string in algebraic notation.
        
        Args:
            move_string: Move in format "3-5" or "7-14-21" for multi-jumps
        
        Returns:
            Move object with parsed information
        
        Raises:
            ValueError: If move format is invalid
        """
        try:
            parts = move_string.strip().split('-')
            
            if len(parts) < 2:
                raise ValueError(f"Invalid move format: '{move_string}'. Expected 'from-to' or 'from-to-to...'")
            
            # Parse all squares in the move
            squares = []
            for part in parts:
                square = int(part.strip())
                if not self.board.is_valid_square(square):
                    raise ValueError(f"Invalid square: {square}. Must be between 1 and 32.")
                squares.append(square)
            
            # Create move object
            from_square = squares[0]
            to_square = squares[-1]
            
            # Determine if this is a capture move
            is_capture = False
            captured_squares = []
            
            if len(squares) > 2:
                # Multi-capture: validate and extract captured squares
                is_capture = True
                captured_squares = self._extract_captured_squares(squares)
            elif len(squares) == 2:
                # Single move or single capture
                if self._is_adjacent(from_square, to_square):
                    # Adjacent move (non-capture)
                    is_capture = False
                elif self._is_jump(from_square, to_square):
                    # Jump (capture)
                    is_capture = True
                    captured = self._get_captured_square(from_square, to_square)
                    if captured:
                        captured_squares = [captured]
                else:
                    raise ValueError(f"Squares {from_square} and {to_square} are not adjacent or a valid jump")
            
            move = Move(
                from_square=from_square,
                to_square=to_square,
                captured_squares=captured_squares,
                is_capture=is_capture,
                is_king_move=False  # Will be set during validation
            )
            
            return move
        
        except ValueError as e:
            raise ValueError(f"Failed to parse move '{move_string}': {e}")
    
    def _is_adjacent(self, from_sq: int, to_sq: int) -> bool:
        """Check if two squares are diagonally adjacent."""
        from_coords = self._square_to_coords(from_sq)
        to_coords = self._square_to_coords(to_sq)
        
        row_diff = abs(from_coords[0] - to_coords[0])
        col_diff = abs(from_coords[1] - to_coords[1])
        
        return row_diff == 1 and col_diff == 1
    
    def _is_jump(self, from_sq: int, to_sq: int) -> bool:
        """Check if this is a valid jump (2 squares diagonally)."""
        from_coords = self._square_to_coords(from_sq)
        to_coords = self._square_to_coords(to_sq)
        
        row_diff = abs(from_coords[0] - to_coords[0])
        col_diff = abs(from_coords[1] - to_coords[1])
        
        return row_diff == 2 and col_diff == 2
    
    def _get_captured_square(self, from_square: int, to_square: int) -> Optional[int]:
        """
        Get the square of a captured piece between from and to squares.
        
        Args:
            from_square: Source square
            to_square: Destination square (must be 2 squares away)
        
        Returns:
            Square number of captured piece, or None if not a valid jump
        """
        from_coords = self._square_to_coords(from_square)
        to_coords = self._square_to_coords(to_square)
        
        # Get the midpoint
        mid_row = (from_coords[0] + to_coords[0]) // 2
        mid_col = (from_coords[1] + to_coords[1]) // 2
        
        return self._coords_to_square_lookup(mid_row, mid_col)
    
    def _extract_captured_squares(self, squares: List[int]) -> List[int]:
        """
        Extract the list of captured squares from a multi-jump sequence.
        
        Args:
            squares: List of squares in the move sequence (at least 3)
        
        Returns:
            List of captured square numbers
        
        Raises:
            ValueError: If the sequence is invalid
        """
        captured = []
        for i in range(len(squares) - 1):
            from_sq = squares[i]
            to_sq = squares[i + 1]
            
            if not self._is_jump(from_sq, to_sq):
                raise ValueError(f"Invalid jump from {from_sq} to {to_sq}: not exactly 2 squares")
            
            captured_sq = self._get_captured_square(from_sq, to_sq)
            if captured_sq is None:
                raise ValueError(f"Cannot determine captured square for jump {from_sq} -> {to_sq}")
            
            captured.append(captured_sq)
        
        return captured
    
    def is_valid_move(self, move: Move, piece_type: int) -> bool:
        """
        Validate a move for a specific piece type.
        
        Args:
            move: Move object to validate
            piece_type: Type of piece making the move (RED, RED_KING, WHITE, WHITE_KING)
        
        Returns:
            True if the move is legal
        
        Raises:
            ValueError: If the move is illegal with explanation
        """
        # Check source square has the piece
        source_piece = self.board.get_piece(move.from_square)
        if source_piece != piece_type:
            raise ValueError(f"No piece of type {piece_type} at square {move.from_square}")
        
        # Check destination is empty
        dest_piece = self.board.get_piece(move.to_square)
        if dest_piece != EMPTY:
            raise ValueError(f"Square {move.to_square} is not empty")
        
        # Check direction is valid
        is_king = piece_type in (RED_KING, WHITE_KING)
        self._validate_direction(move, piece_type, is_king)
        
        # Validate captures if applicable
        if move.is_capture:
            self._validate_captures(move, piece_type)
        else:
            # Non-capture move must be adjacent
            if not self._is_adjacent(move.from_square, move.to_square):
                raise ValueError("Non-capture move must be to an adjacent diagonal square")
        
        # Set is_king_move flag: true if king moved backward
        move.is_king_move = is_king and self._is_backward_move(move, piece_type)
        
        return True
    
    def _validate_direction(self, move: Move, piece_type: int, is_king: bool):
        """
        Validate that the move direction is correct for the piece type.
        
        Args:
            move: Move to validate
            piece_type: Type of piece
            is_king: Whether the piece is a king
        
        Raises:
            ValueError: If direction is invalid
        """
        from_coords = self._square_to_coords(move.from_square)
        to_coords = self._square_to_coords(move.to_square)
        
        # Determine direction
        is_moving_up = to_coords[0] > from_coords[0]
        
        # Red starts at rows 5-7 (top), moves down (row decreases) to reach row 0 for kinging
        # White starts at rows 0-2 (bottom), moves up (row increases) to reach row 7 for kinging
        if piece_type in (RED, RED_KING):
            is_forward = not is_moving_up  # forward = moving down
        else:  # WHITE or WHITE_KING
            is_forward = is_moving_up  # forward = moving up
        
        # Regular pieces can only move forward
        if not is_king and not is_forward:
            raise ValueError("Regular piece cannot move backward")
    
    def _is_backward_move(self, move: Move, piece_type: int) -> bool:
        """Check if a move is in the backward direction for the piece type."""
        from_coords = self._square_to_coords(move.from_square)
        to_coords = self._square_to_coords(move.to_square)
        
        is_moving_up = to_coords[0] > from_coords[0]
        
        if piece_type in (RED, RED_KING):
            return is_moving_up  # backward = moving up
        else:  # WHITE or WHITE_KING
            return not is_moving_up  # backward = moving down
    
    def _validate_captures(self, move: Move, piece_type: int):
        """
        Validate a capture move.
        
        Args:
            move: Move with capture(s) to validate
            piece_type: Type of piece making the move
        
        Raises:
            ValueError: If captures are invalid
        """
        if not move.captured_squares:
            raise ValueError("Move marked as capture but has no captured squares")
        
        for captured_sq in move.captured_squares:
            captured_piece = self.board.get_piece(captured_sq)
            
            # Captured square must have an opponent piece
            if captured_piece == EMPTY:
                raise ValueError(f"Square {captured_sq} is empty, cannot capture")
            
            # Must not capture own piece
            if self._same_color(captured_piece, piece_type):
                raise ValueError(f"Cannot capture own piece at {captured_sq}")
    
    def _same_color(self, piece1: int, piece2: int) -> bool:
        """Check if two pieces are the same color."""
        # Red pieces: RED=1, RED_KING=2
        # White pieces: WHITE=3, WHITE_KING=4
        red_pieces = (RED, RED_KING)
        white_pieces = (WHITE, WHITE_KING)
        
        return (piece1 in red_pieces and piece2 in red_pieces) or \
               (piece1 in white_pieces and piece2 in white_pieces)
    
    def get_available_moves(self, square: int, piece_type: int) -> List[Move]:
        """
        Get all legal non-capture moves available for a piece at the given square.
        
        Args:
            square: Source square
            piece_type: Type of piece
        
        Returns:
            List of valid non-capture Move objects from this square
        """
        piece = self.board.get_piece(square)
        if piece != piece_type:
            return []
        
        moves = []
        is_king = piece_type in (RED_KING, WHITE_KING)
        
        # Check all adjacent diagonal squares
        for neighbor_sq, dr, dc in self._get_adjacent_squares(square):
            neighbor_piece = self.board.get_piece(neighbor_sq)
            
            # Must be empty
            if neighbor_piece != EMPTY:
                continue
            
            # Check direction validity for non-kings
            if not is_king:
                # Red moves down (dr < 0), White moves up (dr > 0)
                if (piece_type in (RED, RED_KING) and dr > 0) or \
                   (piece_type in (WHITE, WHITE_KING) and dr < 0):
                    continue
            
            move = Move(
                from_square=square,
                to_square=neighbor_sq,
                captured_squares=[],
                is_capture=False,
                is_king_move=is_king and self._is_backward_move_direction(dr, piece_type)
            )
            
            try:
                self.is_valid_move(move, piece_type)
                moves.append(move)
            except ValueError:
                pass
        
        return moves
    
    def _is_backward_move_direction(self, dr: int, piece_type: int) -> bool:
        """Check if direction delta indicates backward movement."""
        if piece_type in (RED, RED_KING):
            return dr > 0  # red backward = up (moving away from kinging row)
        else:
            return dr < 0  # white backward = down (moving away from kinging row)
    
    def get_all_captures(self, piece_type: int) -> List[Move]:
        """
        Get all available capture moves for pieces of a given type.
        
        Args:
            piece_type: Type of piece (RED, RED_KING, WHITE, WHITE_KING)
        
        Returns:
            List of all capture moves available for this piece type
        """
        captures = []
        for square in range(1, 33):
            piece = self.board.get_piece(square)
            if piece == piece_type:
                # Find all captures from this square
                square_captures = self._find_captures_from_square(square, piece_type)
                captures.extend(square_captures)
        
        return captures
    
    def _find_captures_from_square(self, square: int, piece_type: int) -> List[Move]:
        """
        Find all capture moves starting from a specific square.
        
        Args:
            square: Source square
            piece_type: Type of piece
        
        Returns:
            List of capture moves from this square
        """
        captures = []
        is_king = piece_type in (RED_KING, WHITE_KING)
        
        # Check all adjacent diagonal neighbors for potential jumps
        for neighbor_sq, dr, dc in self._get_adjacent_squares(square):
            neighbor_piece = self.board.get_piece(neighbor_sq)
            
            # Must have an opponent piece
            if neighbor_piece == EMPTY or self._same_color(neighbor_piece, piece_type):
                continue
            
            # Check direction for non-kings
            if not is_king:
                # Red moves down (dr < 0), White moves up (dr > 0)
                if (piece_type in (RED, RED_KING) and dr > 0) or \
                   (piece_type in (WHITE, WHITE_KING) and dr < 0):
                    continue
            
            # Find landing square (2 squares in same direction)
            from_coords = self._square_to_coords(square)
            landing_sq = self._coords_to_square_lookup(from_coords[0] + 2*dr, from_coords[1] + 2*dc)
            
            if landing_sq is None:
                continue
            
            # Landing square must be empty
            if self.board.get_piece(landing_sq) != EMPTY:
                continue
            
            move = Move(
                from_square=square,
                to_square=landing_sq,
                captured_squares=[neighbor_sq],
                is_capture=True,
                is_king_move=is_king and self._is_backward_move_direction(dr, piece_type)
            )
            
            try:
                self.is_valid_move(move, piece_type)
                captures.append(move)
            except ValueError:
                pass
        
        return captures
    
    def must_capture(self, piece_type: int) -> bool:
        """
        Determine if there are available captures for pieces of a given type.
        
        In checkers, if captures are available, they are mandatory.
        
        Args:
            piece_type: Type of piece (RED, RED_KING, WHITE, WHITE_KING)
        
        Returns:
            True if any capture moves are available for this piece type
        """
        captures = self.get_all_captures(piece_type)
        return len(captures) > 0
