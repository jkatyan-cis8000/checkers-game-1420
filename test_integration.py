"""
Integration tests for the Checkers game.

Tests cover:
- Complete game scenarios from start to finish
- Turn alternation and game flow
- Kinging in realistic scenarios
- Forced captures and capture sequences
- Edge cases and special conditions
- Multi-jump sequences
- Game end detection
"""

import pytest
from board import Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING
from move_validator import Move, MoveValidator
from game_engine import GameEngine


class TestGameFlow:
    """Test basic game flow and turn management."""
    
    def test_simple_game_flow(self):
        """Test a simple sequence of moves."""
        board = Board()
        engine = GameEngine(board)
        validator = MoveValidator(board)
        
        # RED moves
        assert engine.get_current_player() == engine.PLAYER_RED
        move1 = Move(from_square=9, to_square=13, captured_squares=[], 
                    is_capture=False, is_king_move=False)
        engine.apply_move(move1)
        engine.switch_player()
        
        # WHITE moves
        assert engine.get_current_player() == engine.PLAYER_WHITE
        move2 = Move(from_square=25, to_square=21, captured_squares=[], 
                    is_capture=False, is_king_move=False)
        engine.apply_move(move2)
        engine.switch_player()
        
        # Back to RED
        assert engine.get_current_player() == engine.PLAYER_RED
    
    def test_alternating_turns(self):
        """Test that turns alternate between RED and WHITE."""
        board = Board()
        engine = GameEngine(board)
        
        turns = []
        for _ in range(6):
            turns.append(engine.get_current_player())
            engine.switch_player()
        
        expected = [
            engine.PLAYER_RED, engine.PLAYER_WHITE,
            engine.PLAYER_RED, engine.PLAYER_WHITE,
            engine.PLAYER_RED, engine.PLAYER_WHITE,
        ]
        
        assert turns == expected


class TestCaptureSequences:
    """Test capture moves and sequences."""
    
    def test_single_capture_sequence(self):
        """Test a single capture in game flow."""
        board = Board()
        board.clear_board()
        
        # Set up a simple capture
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        
        engine = GameEngine(board)
        
        # RED captures WHITE
        move = Move(from_square=5, to_square=13, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        # Verify capture
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(9) == EMPTY  # Captured piece removed
        assert board.get_piece(13) == RED
    
    def test_double_jump_sequence(self):
        """Test a double jump (multi-capture)."""
        board = Board()
        board.clear_board()
        
        # Set up double jump
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        board.set_piece(17, WHITE)
        
        engine = GameEngine(board)
        
        # RED makes double jump
        move = Move(from_square=5, to_square=25, captured_squares=[9, 17], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        # Verify both pieces captured
        assert board.get_piece(9) == EMPTY
        assert board.get_piece(17) == EMPTY
        assert board.get_piece(25) == RED
    
    def test_triple_jump_sequence(self):
        """Test a triple jump (3 captures)."""
        board = Board()
        board.clear_board()
        
        # Set up triple jump
        board.set_piece(1, RED)
        board.set_piece(5, WHITE)
        board.set_piece(13, WHITE)
        board.set_piece(21, WHITE)
        
        engine = GameEngine(board)
        
        # RED makes triple jump: 1 -> 9 -> 17 -> 25
        move = Move(from_square=1, to_square=25, captured_squares=[5, 13, 21], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        # Verify all pieces captured
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(13) == EMPTY
        assert board.get_piece(21) == EMPTY
        assert board.get_piece(25) == RED


class TestKinging:
    """Test kinging scenarios in game."""
    
    def test_red_kinging_in_game(self):
        """Test RED piece getting kinged during play."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)  # Row 2
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_RED
        
        # RED moves down from row 2 to row 1 (should trigger kinging)
        move = Move(from_square=5, to_square=1, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged
        assert board.get_piece(1) == RED_KING
    
    def test_white_kinging_in_game(self):
        """Test WHITE piece getting kinged during play."""
        board = Board()
        board.clear_board()
        board.set_piece(25, WHITE)  # Row 7
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_WHITE
        
        # WHITE moves up from row 7 to row 8 (should trigger kinging)
        move = Move(from_square=25, to_square=29, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged
        assert board.get_piece(29) == WHITE_KING
    
    def test_kinging_with_capture(self):
        """Test that kinging occurs after a capture move."""
        board = Board()
        board.clear_board()
        board.set_piece(9, RED)  # Row 3
        board.set_piece(13, WHITE)  # Row 4
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_RED
        
        # RED captures WHITE and moves down toward row 1 (kinging row)
        # 9->13 would capture at row 4, but we need a capture that ends at row 1
        board.set_piece(5, RED)  # Row 2
        board.set_piece(2, WHITE)  # Between 5 and 1 (captured at row 1.5, but jump lands at row 0)
        # Actually, let me set this up properly
        board.clear_board()
        board.set_piece(9, RED)  # Row 3, col 0
        board.set_piece(5, WHITE)  # Row 2, col 0 (can be captured)
        # Jump from 9 to 1 captures at 5
        move = Move(from_square=9, to_square=1, captured_squares=[5], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged after capturing (landing at row 1)
        assert board.get_piece(1) == RED_KING
        assert board.get_piece(5) == EMPTY  # Captured piece removed
    
    def test_king_can_move_backward(self):
        """Test that kings can move backward after kinging."""
        board = Board()
        board.clear_board()
        board.set_piece(29, RED_KING)
        
        engine = GameEngine(board)
        validator = MoveValidator(board)
        
        # Kings should be able to move backward
        move = Move(from_square=29, to_square=25, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        # Validate the move
        assert validator.is_valid_move(move, RED_KING)
    
    def test_king_can_capture_backward(self):
        """Test that kings can capture backward."""
        board = Board()
        board.clear_board()
        board.set_piece(29, RED_KING)
        board.set_piece(25, WHITE)
        
        engine = GameEngine(board)
        validator = MoveValidator(board)
        
        # King captures backward
        move = Move(from_square=29, to_square=21, captured_squares=[25], 
                   is_capture=True, is_king_move=False)
        
        # Validate and apply
        assert validator.is_valid_move(move, RED_KING)
        engine.apply_move(move)
        
        assert board.get_piece(29) == EMPTY
        assert board.get_piece(25) == EMPTY
        assert board.get_piece(21) == RED_KING


class TestGameEnd:
    """Test game end conditions."""
    
    def test_game_ends_when_player_loses_all_pieces(self):
        """Test that game ends when current player has no pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, WHITE)
        
        engine = GameEngine(board)
        # RED has no pieces
        
        assert engine.is_game_over()
        assert engine.get_status() == engine.STATUS_WHITE_WINS
    
    def test_game_continues_with_both_players_having_pieces(self):
        """Test that game continues when both players have pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(32, WHITE)
        
        engine = GameEngine(board)
        
        assert not engine.is_game_over()
        assert engine.get_status() == engine.STATUS_ONGOING
    
    def test_game_status_updates_dynamically(self):
        """Test that game status changes as pieces are captured."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, RED)
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_WHITE
        
        # Initially RED has pieces, WHITE doesn't
        assert engine.get_status() == engine.STATUS_RED_WINS
        
        # Add WHITE piece
        board.set_piece(32, WHITE)
        engine.current_player = engine.PLAYER_RED
        
        assert engine.get_status() == engine.STATUS_ONGOING


class TestPieceTracking:
    """Test piece counting in game scenarios."""
    
    def test_piece_count_decreases_with_captures(self):
        """Test that piece count decreases correctly after captures."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(10, WHITE)
        board.set_piece(19, WHITE)
        board.set_piece(28, WHITE)
        
        engine = GameEngine(board)
        
        assert engine.get_piece_count(engine.PLAYER_WHITE) == 3
        
        # Remove a piece: 5 captures 10 landing at 14
        move = Move(from_square=5, to_square=14, captured_squares=[10], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        assert engine.get_piece_count(engine.PLAYER_WHITE) == 2
    
    def test_captured_pieces_count(self):
        """Test tracking of captured pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, WHITE)
        board.set_piece(9, WHITE)
        
        engine = GameEngine(board)
        
        # RED started with 12, now has 1
        assert engine.get_captured_pieces_count(engine.PLAYER_RED) == 11
        
        # WHITE started with 12, now has 2
        assert engine.get_captured_pieces_count(engine.PLAYER_WHITE) == 10


class TestComplexGameScenarios:
    """Test complex game scenarios combining multiple features."""
    
    def test_scenario_red_captures_and_gets_kinged(self):
        """Test a scenario where RED captures and then gets kinged."""
        board = Board()
        board.clear_board()
        
        # RED piece that can capture
        board.set_piece(9, RED)  # Row 3
        # WHITE piece in the way
        board.set_piece(5, WHITE)  # Row 2
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_RED
        
        # RED captures and moves to kinging row (row 1)
        move = Move(from_square=9, to_square=1, captured_squares=[5], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged and capture made
        assert board.get_piece(1) == RED_KING
        assert board.get_piece(5) == EMPTY
    
    def test_scenario_king_makes_backward_capture(self):
        """Test a king making a backward capture."""
        board = Board()
        board.clear_board()
        
        board.set_piece(29, RED_KING)
        board.set_piece(25, WHITE)
        
        engine = GameEngine(board)
        
        # King captures backward
        move = Move(from_square=29, to_square=21, captured_squares=[25], 
                   is_capture=True, is_king_move=True)
        engine.apply_move(move)
        
        assert board.get_piece(29) == EMPTY
        assert board.get_piece(21) == RED_KING
        assert board.get_piece(25) == EMPTY
    
    def test_scenario_multiple_turns_and_captures(self):
        """Test multiple turns with RED capturing, then WHITE responding."""
        board = Board()
        board.clear_board()
        
        # Initial setup
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        board.set_piece(21, WHITE)
        board.set_piece(17, RED)
        
        engine = GameEngine(board)
        
        # RED captures
        move1 = Move(from_square=5, to_square=13, captured_squares=[9], 
                    is_capture=True, is_king_move=False)
        engine.apply_move(move1)
        engine.switch_player()
        
        # WHITE captures back
        move2 = Move(from_square=21, to_square=13, captured_squares=[17], 
                    is_capture=True, is_king_move=False)
        engine.apply_move(move2)
        engine.switch_player()
        
        # Verify final state
        assert board.get_piece(9) == EMPTY
        assert board.get_piece(13) == WHITE
        assert board.get_piece(17) == EMPTY
        assert board.get_piece(21) == EMPTY


class TestEdgeCaseScenarios:
    """Test edge cases in game scenarios."""
    
    def test_corner_piece_movement(self):
        """Test movement of pieces in corner squares."""
        board = Board()
        board.clear_board()
        board.set_piece(32, RED)  # Corner
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_RED
        validator = MoveValidator(board)
        
        # Corner piece should still move - RED at 32 (row 8) can move down
        move = Move(from_square=32, to_square=25, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move, RED)
        
        engine.apply_move(move)
        assert board.get_piece(25) == RED
    
    def test_edge_piece_capture(self):
        """Test capturing with pieces on the edge."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, WHITE)
        
        engine = GameEngine(board)
        
        # Edge piece captures
        move = Move(from_square=1, to_square=9, captured_squares=[5], 
                   is_capture=True, is_king_move=False)
        engine.apply_move(move)
        
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(9) == RED
    
    def test_all_kings_scenario(self):
        """Test game with all pieces being kings."""
        board = Board()
        board.clear_board()
        
        # All kings
        board.set_piece(1, RED_KING)
        board.set_piece(9, WHITE_KING)
        
        engine = GameEngine(board)
        
        # Both should still be kings
        assert board.get_piece(1) == RED_KING
        assert board.get_piece(9) == WHITE_KING
        
        # Both can move in any diagonal direction
        validator = MoveValidator(board)
        
        # Red king at 1 can only move to adjacent square 5
        move_red = Move(from_square=1, to_square=5, captured_squares=[], 
                       is_capture=False, is_king_move=False)
        assert validator.is_valid_move(move_red, RED_KING)


class TestMoveValidationInContext:
    """Test move validation in realistic game contexts."""
    
    def test_cannot_move_to_occupied_square(self):
        """Test that moves to occupied squares are invalid."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, RED)  # Occupied
        
        engine = GameEngine(board)
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=9, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_cannot_capture_own_piece(self):
        """Test that own pieces cannot be captured."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, RED)  # Own piece
        
        engine = GameEngine(board)
        validator = MoveValidator(board)
        
        move = Move(from_square=5, to_square=13, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)
    
    def test_direction_validation_in_context(self):
        """Test direction validation in realistic scenarios."""
        board = Board()
        board.clear_board()
        board.set_piece(9, RED)  # Regular piece at row 3
        
        validator = MoveValidator(board)
        
        # RED regular piece cannot move backward (up, increasing row)
        # RED at 9 (row 3) moving to 17 (row 5) would be moving up (backward for RED)
        move = Move(from_square=9, to_square=17, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        with pytest.raises(ValueError):
            validator.is_valid_move(move, RED)


class TestGameReset:
    """Test game reset functionality."""
    
    def test_reset_clears_modifications(self):
        """Test that reset clears board modifications."""
        board = Board()
        engine = GameEngine(board)
        
        # Modify board - WHITE at 9 moves to 13
        engine.current_player = engine.PLAYER_WHITE
        engine.apply_move(Move(from_square=9, to_square=13, captured_squares=[], 
                              is_capture=False, is_king_move=False))
        engine.switch_player()
        
        # Reset
        engine.reset_game()
        
        # Should be back to initial state
        assert board.get_piece(9) == WHITE
        assert board.get_piece(13) == EMPTY
        assert engine.get_current_player() == engine.PLAYER_RED
    
    def test_multiple_resets(self):
        """Test that multiple resets work correctly."""
        board = Board()
        engine = GameEngine(board)
        
        for _ in range(3):
            # Modify - WHITE at 9 moves to 13
            engine.current_player = engine.PLAYER_WHITE
            engine.apply_move(Move(from_square=9, to_square=13, captured_squares=[], 
                                  is_capture=False, is_king_move=False))
            
            # Reset
            engine.reset_game()
            
            # Check initial state
            assert board.get_piece(9) == WHITE
            assert engine.get_current_player() == engine.PLAYER_RED
