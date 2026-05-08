"""
Unit tests for the Board module.

Tests cover:
- Board initialization and reset
- Piece placement and retrieval
- Valid square validation
- Piece counting (specific and by player)
- Board state management and copying
"""

import pytest
from board import (
    Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING
)


class TestBoardInitialization:
    """Test board initialization and reset."""
    
    def test_board_creates_with_standard_position(self):
        """Test that a new board has the correct starting position."""
        board = Board()
        
        # WHITE pieces should be on squares 1-12 (bottom)
        for square in range(1, 13):
            assert board.get_piece(square) == WHITE, f"Square {square} should have WHITE piece"
        
        # Middle squares 13-20 should be empty
        for square in range(13, 21):
            assert board.get_piece(square) == EMPTY, f"Square {square} should be empty"
        
        # RED pieces should be on squares 21-32 (top)
        for square in range(21, 33):
            assert board.get_piece(square) == RED, f"Square {square} should have RED piece"
    
    def test_reset_board_restores_standard_position(self):
        """Test that reset_board() restores the starting position."""
        board = Board()
        
        # Modify the board
        board.set_piece(1, EMPTY)
        board.set_piece(5, WHITE_KING)
        board.set_piece(26, RED_KING)
        
        # Reset
        board.reset_board()
        
        # Verify standard position is restored
        assert board.get_piece(1) == WHITE
        assert board.get_piece(5) == WHITE
        assert board.get_piece(26) == RED
        assert board.get_piece(32) == RED
    
    def test_clear_board_empties_all_squares(self):
        """Test that clear_board() removes all pieces."""
        board = Board()
        board.clear_board()
        
        for square in range(1, 33):
            assert board.get_piece(square) == EMPTY


class TestPiecePlacement:
    """Test piece placement and retrieval."""
    
    def test_set_and_get_piece(self):
        """Test setting and getting pieces on the board."""
        board = Board()
        board.clear_board()
        
        board.set_piece(1, RED)
        assert board.get_piece(1) == RED
        
        board.set_piece(5, WHITE_KING)
        assert board.get_piece(5) == WHITE_KING
        
        board.set_piece(15, RED_KING)
        assert board.get_piece(15) == RED_KING
    
    def test_clear_piece_sets_to_empty(self):
        """Test that clear_piece() removes a piece."""
        board = Board()
        
        board.clear_piece(1)
        assert board.get_piece(1) == EMPTY
        
        board.clear_piece(32)
        assert board.get_piece(32) == EMPTY
    
    def test_set_piece_with_all_piece_types(self):
        """Test setting all piece types."""
        board = Board()
        board.clear_board()
        
        test_cases = [
            (1, EMPTY),
            (2, RED),
            (3, RED_KING),
            (4, WHITE),
            (5, WHITE_KING),
        ]
        
        for square, piece_type in test_cases:
            board.set_piece(square, piece_type)
            assert board.get_piece(square) == piece_type
    
    def test_invalid_square_raises_error(self):
        """Test that invalid square numbers raise ValueError."""
        board = Board()
        
        with pytest.raises(ValueError):
            board.get_piece(0)
        
        with pytest.raises(ValueError):
            board.get_piece(33)
        
        with pytest.raises(ValueError):
            board.set_piece(-1, RED)
        
        with pytest.raises(ValueError):
            board.set_piece(100, WHITE)
    
    def test_invalid_piece_type_raises_error(self):
        """Test that invalid piece types raise ValueError."""
        board = Board()
        
        with pytest.raises(ValueError):
            board.set_piece(1, 99)
        
        with pytest.raises(ValueError):
            board.set_piece(5, -1)


class TestValidSquares:
    """Test square validation."""
    
    def test_is_valid_square_accepts_valid_range(self):
        """Test that valid squares (1-32) return True."""
        board = Board()
        
        for square in range(1, 33):
            assert board.is_valid_square(square)
    
    def test_is_valid_square_rejects_invalid_range(self):
        """Test that invalid squares return False."""
        board = Board()
        
        invalid_squares = [0, -1, 33, 100, -100]
        for square in invalid_squares:
            assert not board.is_valid_square(square)
    
    def test_is_valid_square_rejects_non_integers(self):
        """Test that non-integer inputs return False."""
        board = Board()
        
        assert not board.is_valid_square(1.5)
        assert not board.is_valid_square("1")
        assert not board.is_valid_square(None)


class TestPieceCounting:
    """Test piece counting methods."""
    
    def test_count_pieces_initial_state(self):
        """Test counting pieces in initial position."""
        board = Board()
        
        assert board.count_pieces(WHITE) == 12  # Squares 1-12
        assert board.count_pieces(RED) == 12  # Squares 21-32
        assert board.count_pieces(RED_KING) == 0
        assert board.count_pieces(WHITE_KING) == 0
        assert board.count_pieces(EMPTY) == 8  # Squares 13-20
    
    def test_count_pieces_after_modifications(self):
        """Test counting pieces after board modifications."""
        board = Board()
        
        board.set_piece(1, WHITE_KING)
        assert board.count_pieces(WHITE) == 11
        assert board.count_pieces(WHITE_KING) == 1
        
        board.clear_piece(2)
        assert board.count_pieces(WHITE) == 10
        
        board.set_piece(26, RED_KING)
        assert board.count_pieces(RED_KING) == 1
    
    def test_count_pieces_invalid_type_raises_error(self):
        """Test that invalid piece types raise ValueError."""
        board = Board()
        
        with pytest.raises(ValueError):
            board.count_pieces(99)
    
    def test_count_player_pieces_red(self):
        """Test counting all red pieces (pawns and kings)."""
        board = Board()
        
        # Initial: 12 red pieces, 0 kings
        assert board.count_player_pieces(RED) == 12
        
        # Add red king
        board.set_piece(21, RED_KING)
        assert board.count_player_pieces(RED) == 12  # 11 pawns + 1 king
        
        # Convert another to king
        board.set_piece(22, RED_KING)
        assert board.count_player_pieces(RED) == 12  # 10 pawns + 2 kings
    
    def test_count_player_pieces_white(self):
        """Test counting all white pieces (pawns and kings)."""
        board = Board()
        
        # Initial: 12 white pieces, 0 kings
        assert board.count_player_pieces(WHITE) == 12
        
        # Add white king
        board.set_piece(1, WHITE_KING)
        assert board.count_player_pieces(WHITE) == 12  # 11 pawns + 1 king
    
    def test_count_player_pieces_invalid_player_raises_error(self):
        """Test that invalid player constant raises ValueError."""
        board = Board()
        
        with pytest.raises(ValueError):
            board.count_player_pieces(99)


class TestBoardStateManagement:
    """Test board state management and copying."""
    
    def test_get_board_state_returns_copy(self):
        """Test that get_board_state() returns a copy, not reference."""
        board = Board()
        state = board.get_board_state()
        
        # Modify the returned state
        state[0] = 99
        
        # Original board should be unchanged
        assert board.get_piece(1) == WHITE  # WHITE pieces now at 1-12
    
    def test_get_board_state_has_correct_length(self):
        """Test that board state has 32 elements."""
        board = Board()
        state = board.get_board_state()
        
        assert len(state) == 32
    
    def test_board_copy_creates_independent_copy(self):
        """Test that board.copy() creates independent copy."""
        board = Board()
        board_copy = board.copy()
        
        # Modify original
        board.set_piece(1, EMPTY)
        board.set_piece(5, RED_KING)
        
        # Copy should be unchanged
        assert board_copy.get_piece(1) == WHITE  # WHITE pieces at 1-12
        assert board_copy.get_piece(5) == WHITE  # WHITE pieces at 1-12
    
    def test_board_copy_matches_original(self):
        """Test that a copy matches the original state."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED_KING)
        board.set_piece(15, WHITE_KING)
        board.set_piece(20, RED)
        
        board_copy = board.copy()
        
        for square in range(1, 33):
            assert board_copy.get_piece(square) == board.get_piece(square)


class TestBoardRepresentation:
    """Test board representation and debugging output."""
    
    def test_repr_includes_board_state(self):
        """Test that __repr__() produces valid output."""
        board = Board()
        repr_str = repr(board)
        
        assert "Board state:" in repr_str
        assert "Square" in repr_str
        assert len(repr_str) > 0


class TestBoardEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_all_squares_can_be_accessed(self):
        """Test that all 32 squares can be accessed and modified."""
        board = Board()
        
        for square in range(1, 33):
            # Test getting
            piece = board.get_piece(square)
            assert piece in (EMPTY, RED, RED_KING, WHITE, WHITE_KING)
            
            # Test setting
            board.set_piece(square, EMPTY)
            assert board.get_piece(square) == EMPTY
    
    def test_board_state_sum_is_valid(self):
        """Test that piece counts add up correctly."""
        board = Board()
        
        empty_count = board.count_pieces(EMPTY)
        red_count = board.count_pieces(RED)
        red_king_count = board.count_pieces(RED_KING)
        white_count = board.count_pieces(WHITE)
        white_king_count = board.count_pieces(WHITE_KING)
        
        total = empty_count + red_count + red_king_count + white_count + white_king_count
        assert total == 32, "All squares must sum to 32"
    
    def test_piece_placement_on_all_squares(self):
        """Test that pieces can be placed on all squares."""
        board = Board()
        board.clear_board()
        
        # Place RED on all even squares
        for square in range(2, 33, 2):
            board.set_piece(square, RED)
        
        # Place WHITE on all odd squares
        for square in range(1, 33, 2):
            board.set_piece(square, WHITE)
        
        # Verify
        for square in range(1, 33):
            if square % 2 == 0:
                assert board.get_piece(square) == RED
            else:
                assert board.get_piece(square) == WHITE
