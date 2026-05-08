"""
Unit tests for the MoveValidator module.

Tests cover:
- Move parsing from algebraic notation
- Move validation (direction, captures, edge cases)
- Capture detection (single and multi-captures)
- King movement rules
- Edge cases (boundary moves, corner pieces)
"""

import pytest
from board import Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING
from move_validator import Move, MoveValidator


class TestMoveParsing:
    """Test move parsing from algebraic notation."""
    
    def test_parse_simple_move(self):
        """Test parsing simple adjacent moves."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move("1-5")
        assert move.from_square == 1
        assert move.to_square == 5
        assert not move.is_capture
        assert move.captured_squares == []
    
    def test_parse_single_capture_move(self):
        """Test parsing single capture moves."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move("5-14")
        assert move.from_square == 5
        assert move.to_square == 14
        # is_capture might be true or false depending on board state
        # This is determined during validation
    
    def test_parse_multi_capture_move(self):
        """Test parsing multi-capture (chain jump) moves."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move("5-14-23")
        assert move.from_square == 5
        assert move.to_square == 23
        assert move.is_capture
        assert len(move.captured_squares) > 0
    
    def test_parse_long_chain_jump(self):
        """Test parsing long chain jumps."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move("5-14-23-32")
        assert move.from_square == 5
        assert move.to_square == 32
        assert move.is_capture
        assert len(move.captured_squares) == 3
    
    def test_parse_move_with_whitespace(self):
        """Test that whitespace is handled correctly."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move(" 1 - 5 ")
        assert move.from_square == 1
        assert move.to_square == 5
    
    def test_parse_invalid_format_raises_error(self):
        """Test that invalid move formats raise ValueError."""
        board = Board()
        validator = MoveValidator(board)
        
        with pytest.raises(ValueError):
            validator.parse_move("5")  # No destination
        
        with pytest.raises(ValueError):
            validator.parse_move("abc")  # Non-numeric
        
        with pytest.raises(ValueError):
            validator.parse_move("")  # Empty
    
    def test_parse_invalid_square_raises_error(self):
        """Test that invalid square numbers raise ValueError."""
        board = Board()
        validator = MoveValidator(board)
        
        with pytest.raises(ValueError):
            validator.parse_move("0-5")  # Invalid source
        
        with pytest.raises(ValueError):
            validator.parse_move("5-33")  # Invalid destination
        
        with pytest.raises(ValueError):
            validator.parse_move("5-9-99")  # Invalid square in chain


class TestMoveValidation:
    """Test move validation logic."""
    
    def test_validate_red_forward_move(self):
        """Test that red pieces can move forward (down)."""
        board = Board()
        board.clear_board()
        board.set_piece(25, RED)  # Row 7
        
        validator = MoveValidator(board)
        
        # RED moves down (forward) from 25 to 21
        move = Move(from_square=25, to_square=21, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move, RED)
    
    def test_validate_red_backward_move_blocked(self):
        """Test that regular red pieces cannot move backward."""
        board = Board()
        board.clear_board()
        board.set_piece(14, RED)
        
        validator = MoveValidator(board)
        
        # Red cannot move backward - 14 to 10 would be backward
        move = Move(from_square=14, to_square=10, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_validate_white_forward_move(self):
        """Test that white pieces can move forward (down)."""
        board = Board()
        board.clear_board()
        board.set_piece(14, WHITE)
        
        validator = MoveValidator(board)
        
        # White moves down (forward) from 14 to 10
        move = Move(from_square=14, to_square=10, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move, WHITE)
    
    def test_validate_white_backward_move_blocked(self):
        """Test that regular white pieces cannot move backward."""
        board = Board()
        board.clear_board()
        board.set_piece(5, WHITE)
        
        validator = MoveValidator(board)
        
        # White cannot move backward - 5 to 9 would be backward
        move = Move(from_square=5, to_square=9, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, WHITE)
    
    def test_validate_red_king_can_move_backward(self):
        """Test that red kings can move backward."""
        board = Board()
        board.clear_board()
        board.set_piece(14, RED_KING)
        
        validator = MoveValidator(board)
        
        # Red king can move backward (down)
        move = Move(from_square=14, to_square=10, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move, RED_KING)
    
    def test_validate_white_king_can_move_backward(self):
        """Test that white kings can move backward."""
        board = Board()
        board.clear_board()
        board.set_piece(10, WHITE_KING)
        
        validator = MoveValidator(board)
        
        # White king can move backward (up)
        move = Move(from_square=10, to_square=14, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move, WHITE_KING)
    
    def test_validate_destination_must_be_empty(self):
        """Test that destination square must be empty."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(1, WHITE)  # Occupied destination
        
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=1, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_validate_source_must_have_piece(self):
        """Test that source square must have the piece."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        
        validator = MoveValidator(board)
        
        # Try to move from empty square
        move = Move(from_square=1, to_square=5, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_validate_non_adjacent_non_capture_fails(self):
        """Test that non-adjacent moves fail if not captures."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        
        validator = MoveValidator(board)
        
        # Try moving to non-adjacent square without capturing
        move = Move(from_square=5, to_square=14, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)


class TestCaptures:
    """Test capture move validation."""
    
    def test_validate_single_capture(self):
        """Test validation of a single capture move."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)  # Piece to capture
        
        validator = MoveValidator(board)
        
        # Red captures white piece at 9, landing at 14
        move = Move(from_square=5, to_square=14, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        assert validator.is_valid_move(move, RED)
    
    def test_validate_capture_must_have_opponent_piece(self):
        """Test that captures require opponent pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        # No piece at 9 to capture
        
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=14, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_validate_cannot_capture_own_piece(self):
        """Test that players cannot capture their own pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, RED)  # Own piece
        
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=14, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_validate_multi_capture(self):
        """Test validation of multi-capture (chain jump)."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)  # First capture
        board.set_piece(18, WHITE)  # Second capture
        
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=27, captured_squares=[9, 18], 
                   is_capture=True, is_king_move=False)
        assert validator.is_valid_move(move, RED)
    
    def test_get_available_moves_excludes_occupied_squares(self):
        """Test that available moves don't include occupied squares."""
        board = Board()
        
        # Red piece at 5, red piece at 9 blocks one diagonal
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, RED)  # Blocks one diagonal
        
        validator = MoveValidator(board)
        moves = validator.get_available_moves(5, RED)
        
        # Should have at most 1 move (the other diagonal)
        assert len(moves) <= 1


class TestCoordinates:
    """Test coordinate system and adjacency."""
    
    def test_adjacent_squares(self):
        """Test adjacency of specific squares."""
        board = Board()
        validator = MoveValidator(board)
        
        # Square 1 is adjacent to 5
        assert validator._is_adjacent(1, 5)
        # Square 5 is adjacent to 1, 2, 9, 10
        assert validator._is_adjacent(5, 1)
        assert validator._is_adjacent(5, 2)
        assert validator._is_adjacent(5, 9)
        assert validator._is_adjacent(5, 10)
    
    def test_non_adjacent_squares(self):
        """Test non-adjacent squares."""
        board = Board()
        validator = MoveValidator(board)
        
        assert not validator._is_adjacent(1, 9)  # Too far
        assert not validator._is_adjacent(1, 1)  # Same square
    
    def test_jump_distance(self):
        """Test that jumps are exactly 2 squares."""
        board = Board()
        validator = MoveValidator(board)
        
        assert validator._is_jump(1, 10)  # Valid jump
        assert validator._is_jump(5, 14)  # Valid jump
        assert not validator._is_jump(5, 1)  # Only 1 square away (adjacent)
        assert not validator._is_jump(1, 32)  # Too far


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_corner_square_movements(self):
        """Test movements from corner squares."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)  # Corner
        
        validator = MoveValidator(board)
        moves = validator.get_available_moves(1, RED)
        
        # Corner square should have valid moves
        assert len(moves) > 0
    
    def test_edge_piece_limited_moves(self):
        """Test that edge pieces have fewer move options."""
        board = Board()
        board.clear_board()
        
        # Corner piece
        board.set_piece(1, RED)
        validator = MoveValidator(board)
        edge_moves = len(validator.get_available_moves(1, RED))
        
        # Center piece should have more options
        board.clear_board()
        board.set_piece(14, RED)
        validator = MoveValidator(board)
        center_moves = len(validator.get_available_moves(14, RED))
        
        # Edge should have fewer options
        assert edge_moves <= center_moves
    
    def test_extract_captured_squares_validates_distance(self):
        """Test that extracted captures validate jump distances."""
        board = Board()
        validator = MoveValidator(board)
        
        # Valid chain: each step is a 2-square jump
        try:
            captured = validator._extract_captured_squares([5, 14, 23])
            assert len(captured) == 2
        except ValueError:
            pytest.fail("Valid capture sequence should not raise error")
    
    def test_piece_cannot_move_to_same_square(self):
        """Test that pieces cannot move to their current square."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        
        validator = MoveValidator(board)
        
        move = Move(from_square=1, to_square=1, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)


class TestMultiCaptureParsing:
    """Test parsing and validation of multi-capture sequences."""
    
    def test_parse_three_capture_chain(self):
        """Test parsing a 3-jump chain."""
        board = Board()
        validator = MoveValidator(board)
        
        move = validator.parse_move("5-14-23-32")
        assert move.from_square == 5
        assert move.to_square == 32
        assert move.is_capture
        assert len(move.captured_squares) == 3
    
    def test_capture_squares_extracted_correctly(self):
        """Test that captured squares are extracted correctly."""
        board = Board()
        board.clear_board()
        
        # Set up a valid capture sequence
        board.set_piece(5, RED)
        board.set_piece(10, WHITE)  # The piece between 5 and 14
        
        validator = MoveValidator(board)
        
        # Get the captured squares between two positions
        # Square 5 at (1,1) and square 14 at (3,3) have midpoint at (2,2) = square 10
        captured = validator._get_captured_square(5, 14)
        assert captured == 10


class TestMoveObject:
    """Test the Move data class."""
    
    def test_move_creation(self):
        """Test creating Move objects."""
        move = Move(from_square=5, to_square=1, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        assert move.from_square == 5
        assert move.to_square == 1
        assert move.captured_squares == []
        assert not move.is_capture
        assert not move.is_king_move
    
    def test_move_repr_non_capture(self):
        """Test Move representation for non-capture."""
        move = Move(from_square=5, to_square=1, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        repr_str = repr(move)
        assert "5" in repr_str
        assert "1" in repr_str
    
    def test_move_repr_capture(self):
        """Test Move representation for capture."""
        move = Move(from_square=5, to_square=14, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        
        repr_str = repr(move)
        assert "captures" in repr_str
        assert "9" in repr_str
