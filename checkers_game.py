"""
Main game coordinator for the Checkers game.

This module provides the CheckersGame class that orchestrates all components:
- Board: manages piece positions
- GameEngine: handles game state and rules
- MoveValidator: parses moves and validates legality
- Display: renders board and messages

The CheckersGame class runs the main game loop, handling:
- Turn alternation between RED and WHITE
- Move input and parsing
- Move validation and application
- Mandatory capture enforcement
- Game end detection
- User-friendly error messages
"""

from board import Board, RED, WHITE, RED_KING, WHITE_KING
from game_engine import GameEngine
from move_validator import MoveValidator
import display


class CheckersGame:
    """
    Main game coordinator for Checkers.
    
    Orchestrates the board, game engine, and move validator to run
    a complete game loop with user interaction.
    """
    
    def __init__(self):
        """Initialize the game with all components."""
        self.board = Board()
        self.engine = GameEngine(self.board)
        self.validator = MoveValidator(self.board)
        self.game_over = False
        self.winner = None
    
    def reset(self):
        """Reset the game to initial state."""
        self.board.reset_board()
        self.engine.reset_game()
        self.validator = MoveValidator(self.board)  # Create fresh validator
        self.game_over = False
        self.winner = None
    
    def display_board(self):
        """Display the current board state."""
        display.render_board(self.board)
        print(display.render_board(self.board))
    
    def display_game_status(self):
        """Display game status and whose turn it is."""
        current_player = self.engine.get_current_player()
        red_pieces = self.engine.get_piece_count(GameEngine.PLAYER_RED)
        white_pieces = self.engine.get_piece_count(GameEngine.PLAYER_WHITE)
        
        player_name = "RED" if current_player == GameEngine.PLAYER_RED else "WHITE"
        print(f"\nCurrent turn: {player_name}")
        print(f"Red pieces: {red_pieces} | White pieces: {white_pieces}")
    
    def get_player_move(self):
        """
        Get move input from current player.
        
        Returns:
            Tuple (move_string, command) where one is the move notation
            or command entered, and the other is None.
            - ("3-5", None) for a move
            - (None, "help") for help command
            - (None, "reset") for reset command
            - (None, "exit") for exit command
        
        Returns None on input error.
        """
        current_player = self.engine.get_current_player()
        player_name = "RED" if current_player == GameEngine.PLAYER_RED else "WHITE"
        
        try:
            user_input = input(f"{player_name} player, enter your move (e.g., '3-5' or '7-14-21'): ").strip()
            
            if not user_input:
                print("❌ Invalid input: Move cannot be empty")
                return None
            
            # Check for commands
            if user_input.lower() == "help":
                return (None, "help")
            elif user_input.lower() == "reset":
                return (None, "reset")
            elif user_input.lower() in ("quit", "exit"):
                return (None, "exit")
            
            # Otherwise treat as move notation
            return (user_input, None)
        
        except KeyboardInterrupt:
            return (None, "exit")
        except EOFError:
            return (None, "exit")
    
    def parse_and_validate_move(self, move_string):
        """
        Parse and validate a move string.
        
        Args:
            move_string: Move notation like "3-5" or "7-14-21"
        
        Returns:
            Move object if valid, None if invalid (error message printed)
        """
        try:
            # Parse the move notation
            move = self.validator.parse_move(move_string)
            
            # Get current player's piece type
            current_player = self.engine.get_current_player()
            piece_type = RED if current_player == GameEngine.PLAYER_RED else WHITE
            
            # Get the actual piece at the source square
            source_piece = self.board.get_piece(move.from_square)
            
            # Validate move legality
            if source_piece not in (piece_type, RED_KING if current_player == GameEngine.PLAYER_RED else WHITE_KING):
                print(f"❌ Illegal move: You don't have a piece at square {move.from_square}")
                return None
            
            # Validate using the validator
            self.validator.is_valid_move(move, source_piece)
            
            # Check mandatory capture rule
            has_forced_captures = self.engine.has_forced_captures(self.validator)
            if has_forced_captures and not move.is_capture:
                print("❌ Illegal move: You must capture if a capture is available!")
                return None
            
            return move
        
        except ValueError as e:
            print(f"❌ Illegal move: {e}")
            return None
    
    def apply_move(self, move):
        """
        Apply a validated move to the board.
        
        Args:
            move: Move object to apply
        
        Returns:
            True if move applied successfully, False otherwise
        """
        try:
            # Store if this was a capture and if a king was made
            was_capture = move.is_capture
            source_piece = self.board.get_piece(move.from_square)
            
            # Apply the move (handles piece movement, captures, and kinging)
            self.engine.apply_move(move)
            
            # Display move result
            destination_piece = self.board.get_piece(move.to_square)
            is_king = destination_piece in (RED_KING, WHITE_KING)
            
            display.show_move_result(move, is_capture=was_capture, is_king=is_king and not (source_piece in (RED_KING, WHITE_KING)))
            
            # Switch to the other player
            self.engine.switch_player()
            
            return True
        
        except ValueError as e:
            print(f"❌ Error applying move: {e}")
            return False
    
    def check_game_end(self):
        """
        Check if the game has ended and determine the winner.
        
        Returns:
            True if game is over, False otherwise
        """
        # Check if current player has no pieces
        current_player = self.engine.get_current_player()
        pieces_count = self.engine.get_piece_count(current_player)
        
        if pieces_count == 0:
            # Current player lost all pieces
            self.game_over = True
            self.winner = GameEngine.PLAYER_WHITE if current_player == GameEngine.PLAYER_RED else GameEngine.PLAYER_RED
            return True
        
        # Check if current player has no legal moves
        # Get piece type for current player
        piece_type = RED if current_player == GameEngine.PLAYER_RED else WHITE
        
        # First check if any captures available (mandatory)
        has_captures = self.engine.has_forced_captures(self.validator)
        
        if has_captures:
            # Player has captures available, game continues
            return False
        
        # No forced captures - check if any regular moves available
        has_moves = False
        for square in range(1, 33):
            piece = self.board.get_piece(square)
            if piece in (piece_type, RED_KING if current_player == GameEngine.PLAYER_RED else WHITE_KING):
                moves = self.validator.get_available_moves(square, piece)
                if moves:
                    has_moves = True
                    break
        
        if not has_moves:
            # Current player has no moves available
            self.game_over = True
            self.winner = GameEngine.PLAYER_WHITE if current_player == GameEngine.PLAYER_RED else GameEngine.PLAYER_RED
            return True
        
        return False
    
    def handle_command(self, command):
        """
        Handle a user command.
        
        Args:
            command: Command string ("help", "reset", "exit")
        
        Returns:
            False if should exit game loop, True to continue
        """
        if command == "help":
            display.show_help()
            return True
        elif command == "reset":
            print("\nGame reset. Starting new game...\n")
            self.reset()
            return True
        elif command == "exit":
            print("\nExiting game. Goodbye!\n")
            return False
        else:
            return True
    
    def run_game_loop(self):
        """Run the main game loop until game is over or user exits."""
        display.show_game_start()
        
        while not self.game_over:
            # Display board and status
            self.display_board()
            self.display_game_status()
            
            # Get player input
            move_input = self.get_player_move()
            if move_input is None:
                # Input error, try again
                continue
            
            move_string, command = move_input
            
            # Handle commands
            if command:
                if not self.handle_command(command):
                    return  # Exit game
                continue
            
            # Parse and validate move
            move = self.parse_and_validate_move(move_string)
            if move is None:
                # Invalid move, try again
                continue
            
            # Apply the move
            if not self.apply_move(move):
                # Error applying move, try again
                continue
            
            # Check if game has ended
            if self.check_game_end():
                break
            
            # Switch to next player
            self.engine.switch_player()
        
        # Game over - display final board and winner
        print("\n")
        self.display_board()
        if self.winner:
            winner_name = "RED" if self.winner == GameEngine.PLAYER_RED else "WHITE"
            display.show_game_over(self.winner)
            print(f"🎉 {winner_name} WINS! 🎉\n")
        else:
            print("Game ended.\n")


def main():
    """Entry point for the game."""
    game = CheckersGame()
    game.run_game_loop()


if __name__ == "__main__":
    main()
