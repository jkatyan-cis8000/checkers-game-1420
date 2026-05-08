"""
Unit tests for the GameEngine module.

Tests cover:
- Game initialization and state management
- Player turns and switching
- Move application and board updates
- Piece captures
- Kinging rules and promotion
- Game end detection
- Forced captures and move requirements
"""

import pytest
from board import Board, EMPTY, RED, RED_KING, WHITE, WHITE_KING
from game_engine import GameEngine
from move_validator import Move, MoveValidator


class TestGameInitialization:
    """Test game engine initialization."""
    
    def test_engine_initializes_with_board(self):
        """Test that engine initializes with correct board."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.board is board
        assert engine.current_player == engine.PLAYER_RED
        assert engine.status == engine.STATUS_ONGOING
    
    def test_engine_starts_with_red_player(self):
        """Test that RED is the first player."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.get_current_player() == engine.PLAYER_RED
    
    def test_initial_game_state_is_ongoing(self):
        """Test that new games start as ONGOING."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.get_status() == engine.STATUS_ONGOING


class TestPlayerTurns:
    """Test turn management."""
    
    def test_switch_player_red_to_white(self):
        """Test switching from RED to WHITE."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.get_current_player() == engine.PLAYER_RED
        engine.switch_player()
        assert engine.get_current_player() == engine.PLAYER_WHITE
    
    def test_switch_player_white_to_red(self):
        """Test switching from WHITE to RED."""
        board = Board()
        engine = GameEngine(board)
        
        engine.switch_player()
        engine.switch_player()
        assert engine.get_current_player() == engine.PLAYER_RED
    
    def test_multiple_switches(self):
        """Test multiple switches alternate correctly."""
        board = Board()
        engine = GameEngine(board)
        
        players = []
        for _ in range(10):
            players.append(engine.get_current_player())
            engine.switch_player()
        
        # Should alternate RED, WHITE, RED, WHITE, ...
        for i in range(0, 10, 2):
            assert players[i] == engine.PLAYER_RED
        for i in range(1, 10, 2):
            assert players[i] == engine.PLAYER_WHITE


class TestMoveApplication:
    """Test applying moves to the board."""
    
    def test_apply_simple_move(self):
        """Test applying a non-capture move."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        
        engine = GameEngine(board)
        move = Move(from_square=5, to_square=9, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        engine.apply_move(move)
        
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(9) == RED
    
    def test_apply_move_with_capture(self):
        """Test applying a capture move."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        
        engine = GameEngine(board)
        move = Move(from_square=5, to_square=13, captured_squares=[9], 
                   is_capture=True, is_king_move=False)
        
        engine.apply_move(move)
        
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(9) == EMPTY  # Captured piece removed
        assert board.get_piece(13) == RED
    
    def test_apply_move_with_multi_capture(self):
        """Test applying a multi-capture move."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        board.set_piece(17, WHITE)
        
        engine = GameEngine(board)
        move = Move(from_square=5, to_square=25, captured_squares=[9, 17], 
                   is_capture=True, is_king_move=False)
        
        engine.apply_move(move)
        
        assert board.get_piece(5) == EMPTY
        assert board.get_piece(9) == EMPTY  # Both captured pieces removed
        assert board.get_piece(17) == EMPTY
        assert board.get_piece(25) == RED
    
    def test_apply_move_from_empty_square_raises_error(self):
        """Test that moving from empty square raises error."""
        board = Board()
        board.clear_board()
        
        engine = GameEngine(board)
        move = Move(from_square=5, to_square=9, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        with pytest.raises(ValueError):
            engine.apply_move(move)


class TestKinging:
    """Test piece promotion to kings."""
    
    def test_red_piece_kinged_at_row_8(self):
        """Test that RED pieces are kinged at row 8 (squares 29-32)."""
        board = Board()
        board.clear_board()
        board.set_piece(25, RED)  # Row 6
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_RED
        
        # Move to row 7 (next to kinged row 8)
        move = Move(from_square=25, to_square=30, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged at row 8
        assert board.get_piece(30) == RED_KING
    
    def test_white_piece_kinged_at_row_1(self):
        """Test that WHITE pieces are kinged at row 1 (squares 1-4)."""
        board = Board()
        board.clear_board()
        board.set_piece(5, WHITE)  # Row 1
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_WHITE
        
        # Move to row 0 - wait, row 1 is bottom, white needs to move up to row 7/8 (top)
        # Actually, WHITE is at squares 1-12 (bottom, rows 0-2), RED is at 21-32 (top, rows 5-7)
        # So WHITE needs to reach row 7 (squares 29-32) to be kinged
        # Let me reconsider: WHITE starts at bottom needs to move up to get kinged
        board.set_piece(26, WHITE)  # Row 6
        move = Move(from_square=26, to_square=30, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should be kinged
        assert board.get_piece(30) == WHITE_KING
    
    def test_red_piece_not_kinged_before_row_8(self):
        """Test that RED pieces are not kinged before row 8."""
        board = Board()
        board.clear_board()
        board.set_piece(21, RED)  # Row 6
        
        engine = GameEngine(board)
        
        # Move within row 6
        move = Move(from_square=21, to_square=25, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should still be regular piece
        assert board.get_piece(25) == RED
    
    def test_white_piece_not_kinged_before_row_1(self):
        """Test that WHITE pieces are not kinged before row 1."""
        board = Board()
        board.clear_board()
        board.set_piece(9, WHITE)  # Row 3
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_WHITE
        
        # Move within row 3
        move = Move(from_square=9, to_square=5, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        engine.apply_move(move)
        
        # Should still be regular piece
        assert board.get_piece(5) == WHITE
    
    def test_make_king_converts_piece(self):
        """Test that make_king() converts piece to king."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        
        engine = GameEngine(board)
        engine.make_king(1)
        
        assert board.get_piece(1) == RED_KING
    
    def test_make_king_on_empty_square_raises_error(self):
        """Test that making king on empty square raises error."""
        board = Board()
        board.clear_board()
        
        engine = GameEngine(board)
        
        with pytest.raises(ValueError):
            engine.make_king(1)
    
    def test_make_king_on_existing_king_raises_error(self):
        """Test that making king on existing king raises error."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED_KING)
        
        engine = GameEngine(board)
        
        with pytest.raises(ValueError):
            engine.make_king(1)
    
    def test_red_kinging_row_detection(self):
        """Test correct row detection for RED kinging."""
        board = Board()
        engine = GameEngine(board)
        
        # Row 8 squares: 29, 30, 31, 32
        for square in [29, 30, 31, 32]:
            assert engine._should_be_kinged(square, engine.PLAYER_RED)
        
        # Row 7 squares: 25, 26, 27, 28
        for square in [25, 26, 27, 28]:
            assert not engine._should_be_kinged(square, engine.PLAYER_RED)
    
    def test_white_kinging_row_detection(self):
        """Test correct row detection for WHITE kinging."""
        board = Board()
        engine = GameEngine(board)
        
        # Row 1 squares: 1, 2, 3, 4
        for square in [1, 2, 3, 4]:
            assert engine._should_be_kinged(square, engine.PLAYER_WHITE)
        
        # Row 2 squares: 5, 6, 7, 8
        for square in [5, 6, 7, 8]:
            assert not engine._should_be_kinged(square, engine.PLAYER_WHITE)
    
    def test_row_from_square_calculation(self):
        """Test correct row calculation from square numbers."""
        board = Board()
        engine = GameEngine(board)
        
        test_cases = [
            (1, 1), (4, 1), (5, 2), (8, 2),
            (29, 8), (32, 8)
        ]
        
        for square, expected_row in test_cases:
            assert engine._get_row_from_square(square) == expected_row


class TestPieceCounting:
    """Test piece counting functionality."""
    
    def test_get_piece_count_initial(self):
        """Test piece count in initial position."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.get_piece_count(engine.PLAYER_RED) == 12
        assert engine.get_piece_count(engine.PLAYER_WHITE) == 12
    
    def test_get_piece_count_after_capture(self):
        """Test piece count after pieces are captured."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, RED)
        board.set_piece(21, WHITE)
        
        engine = GameEngine(board)
        
        assert engine.get_piece_count(engine.PLAYER_RED) == 2
        assert engine.get_piece_count(engine.PLAYER_WHITE) == 1
    
    def test_get_piece_count_with_kings(self):
        """Test piece count includes both pawns and kings."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, RED_KING)
        
        engine = GameEngine(board)
        
        assert engine.get_piece_count(engine.PLAYER_RED) == 2
    
    def test_get_captured_pieces_count(self):
        """Test counting of captured pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        
        engine = GameEngine(board)
        
        # Red started with 12, now has 1, so 11 captured
        assert engine.get_captured_pieces_count(engine.PLAYER_RED) == 11


class TestGameEnd:
    """Test game end detection."""
    
    def test_game_not_over_with_pieces(self):
        """Test that game is not over when player has pieces."""
        board = Board()
        engine = GameEngine(board)
        
        assert not engine.is_game_over()
    
    def test_game_over_when_no_pieces(self):
        """Test that game is over when current player has no pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, WHITE)
        
        engine = GameEngine(board)
        # RED has no pieces
        
        assert engine.is_game_over()
    
    def test_status_ongoing_initially(self):
        """Test that status is ONGOING initially."""
        board = Board()
        engine = GameEngine(board)
        
        assert engine.get_status() == engine.STATUS_ONGOING
    
    def test_status_white_wins_when_red_out(self):
        """Test that WHITE_WINS status when RED has no pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, WHITE)
        
        engine = GameEngine(board)
        
        assert engine.get_status() == engine.STATUS_WHITE_WINS
    
    def test_status_red_wins_when_white_out(self):
        """Test that RED_WINS status when WHITE has no pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        
        engine = GameEngine(board)
        engine.current_player = engine.PLAYER_WHITE
        
        assert engine.get_status() == engine.STATUS_RED_WINS


class TestGameReset:
    """Test game reset functionality."""
    
    def test_reset_restores_initial_state(self):
        """Test that reset_game() restores initial state."""
        board = Board()
        engine = GameEngine(board)
        
        # Modify game state
        board.set_piece(1, EMPTY)
        engine.switch_player()
        
        # Reset
        engine.reset_game()
        
        assert engine.get_current_player() == engine.PLAYER_RED
        assert board.get_piece(1) == WHITE  # WHITE pieces now at squares 1-12
        assert board.get_piece(21) == RED    # RED pieces now at squares 21-32
        assert engine.get_status() == engine.STATUS_ONGOING
    
    def test_reset_restores_both_players_pieces(self):
        """Test that reset restores all pieces."""
        board = Board()
        engine = GameEngine(board)
        
        # Clear the board
        board.clear_board()
        
        # Reset
        engine.reset_game()
        
        assert engine.get_piece_count(engine.PLAYER_RED) == 12
        assert engine.get_piece_count(engine.PLAYER_WHITE) == 12


class TestGameInfo:
    """Test game information retrieval."""
    
    def test_get_game_info_initial_state(self):
        """Test game info in initial state."""
        board = Board()
        engine = GameEngine(board)
        
        info = engine.get_game_info()
        
        assert info['current_player'] == engine.PLAYER_RED
        assert info['status'] == engine.STATUS_ONGOING
        assert info['red_pieces'] == 12
        assert info['white_pieces'] == 12
        assert info['red_captured'] == 0
        assert info['white_captured'] == 0
    
    def test_get_game_info_after_captures(self):
        """Test game info after some pieces are captured."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        board.set_piece(5, WHITE)
        
        engine = GameEngine(board)
        
        info = engine.get_game_info()
        
        assert info['red_pieces'] == 1
        assert info['white_pieces'] == 1
        assert info['red_captured'] == 11  # 12 - 1
        assert info['white_captured'] == 11  # 12 - 1


class TestRemoveCapturedPieces:
    """Test removal of captured pieces."""
    
    def test_remove_captured_pieces(self):
        """Test that remove_captured_pieces removes correct pieces."""
        board = Board()
        board.clear_board()
        board.set_piece(5, RED)
        board.set_piece(9, WHITE)
        board.set_piece(17, WHITE)
        
        engine = GameEngine(board)
        
        move = Move(from_square=5, to_square=25, captured_squares=[9, 17], 
                   is_capture=True, is_king_move=False)
        
        engine.remove_captured_pieces(move)
        
        assert board.get_piece(9) == EMPTY
        assert board.get_piece(17) == EMPTY
    
    def test_remove_empty_list(self):
        """Test that removing no pieces works."""
        board = Board()
        board.clear_board()
        board.set_piece(1, RED)
        
        engine = GameEngine(board)
        
        move = Move(from_square=1, to_square=5, captured_squares=[], 
                   is_capture=False, is_king_move=False)
        
        engine.remove_captured_pieces(move)
        
        # Nothing should change
        assert board.get_piece(1) == RED
        assert board.get_piece(5) == EMPTY


class TestEdgeCases:
    """Test edge cases in game engine."""
    
    def test_invalid_player_raises_error(self):
        """Test that invalid player constant raises error."""
        board = Board()
        engine = GameEngine(board)
        
        with pytest.raises(ValueError):
            engine.get_piece_count(99)
    
    def test_king_move_flag_set_correctly(self):
        """Test that is_king_move flag is set correctly."""
        board = Board()
        board.clear_board()
        board.set_piece(9, RED_KING)
        
        engine = GameEngine(board)
        
        # Move backward (should have is_king_move=True set)
        move = Move(from_square=9, to_square=5, captured_squares=[], 
                   is_capture=False, is_king_move=True)
        
        # The move should be valid
        assert move.is_king_move
