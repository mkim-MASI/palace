"""Palace game logic and state management."""

from enum import Enum, auto
from typing import List, Optional, Tuple
from card import Card, Deck, Rank, create_standard_deck
from player import Player


class GamePhase(Enum):
    """Phases of the Palace game."""
    SETUP = auto()           # Players selecting face-up cards
    DETERMINE_START = auto() # Determining who goes first
    PLAYING = auto()         # Main gameplay
    GAME_OVER = auto()       # Game has ended


class TurnState(Enum):
    """State of the current turn."""
    NORMAL = auto()          # Normal turn
    MUST_PLAY_AGAIN = auto() # Must play another card (after 2 or 10)
    BLIND_PLAY = auto()      # Playing a face-down card blindly


class PalaceGame:
    """Main game class for Palace card game."""
    
    def __init__(self, player_names: List[str], human_index: int = 0):
        """Initialize the Palace game.
        
        Args:
            player_names: List of player names
            human_index: Index of the human player (0 = first player is human)
        """
        self.deck = create_standard_deck()
        self.players: List[Player] = []
        self.face_up_pile: List[Card] = []
        
        # Create players
        for i, name in enumerate(player_names):
            is_human = (i == human_index)
            self.players.append(Player(name, is_human))
        
        self.human_player = self.players[human_index]
        
        # Game state
        self.phase = GamePhase.SETUP
        self.turn_state = TurnState.NORMAL
        self.current_player_index = 0
        self.seven_lock = False  # True if next player must play <= 7
        self.seven_lock_player: Optional[int] = None  # Index of player who must play <= 7
        self.winner: Optional[Player] = None
        self.setup_selections: dict[int, List[Card]] = {}  # Player index -> selected cards
        
        # Deal initial cards
        self._deal_initial_cards()
    
    def _deal_initial_cards(self) -> None:
        """Deal 6 cards to each player's hand."""
        for player in self.players:
            cards = self.deck.draw(6)
            player.add_to_hand(cards)
    
    def get_current_player(self) -> Player:
        """Get the current player."""
        return self.players[self.current_player_index]
    
    def get_next_player_index(self) -> int:
        """Get the index of the next player (counter-clockwise)."""
        return (self.current_player_index - 1) % len(self.players)
    
    def advance_to_next_player(self) -> Player:
        """Advance to the next player and return them."""
        self.current_player_index = self.get_next_player_index()
        return self.get_current_player()
    
    def get_top_card(self) -> Optional[Card]:
        """Get the top card of the face-up pile."""
        if self.face_up_pile:
            return self.face_up_pile[-1]
        return None
    
    # ==================== SETUP PHASE ====================
    
    def human_select_face_up_cards(self, cards: List[Card]) -> bool:
        """Human player selects 3 cards to place face-up.
        
        Args:
            cards: List of 3 cards from hand to place face-up
            
        Returns:
            True if selection was valid and applied
        """
        if self.phase != GamePhase.SETUP:
            return False
        
        if len(cards) != 3:
            return False
        
        # Verify cards are in player's hand
        for card in cards:
            if card not in self.human_player.hand:
                return False
        
        # Remove from hand and add to face-up
        self.human_player.remove_from_hand(cards)
        for card in cards:
            self.human_player.add_face_up_card(card)
        
        self.setup_selections[0] = cards
        return True
    
    def complete_setup(self) -> None:
        """Complete setup phase - AI players select their face-up cards."""
        # AI players select their face-up cards
        for i, player in enumerate(self.players):
            if not player.is_human and i not in self.setup_selections:
                selected = player.setup_phase_select_cards(3)
                for card in selected:
                    player.hand.remove(card)
                    player.add_face_up_card(card)
                self.setup_selections[i] = selected
        
        # Determine who goes first (lowest face-up card)
        self._determine_first_player()
        
        self.phase = GamePhase.PLAYING
    
    def _determine_first_player(self) -> None:
        """Determine which player goes first based on lowest face-up card."""
        lowest_card: Optional[Card] = None
        lowest_player_index = 0
        
        for i, player in enumerate(self.players):
            if player.face_up:
                # Find lowest card in player's face-up cards
                player_lowest = min(player.face_up, key=lambda c: (c.rank.game_value, c.suit.value))
                
                if lowest_card is None or self._compare_cards(player_lowest, lowest_card) < 0:
                    lowest_card = player_lowest
                    lowest_player_index = i
        
        self.current_player_index = lowest_player_index
    
    def _compare_cards(self, card1: Card, card2: Card) -> int:
        """Compare two cards for determining first player.
        
        Returns negative if card1 < card2, positive if card1 > card2, 0 if equal.
        """
        # Compare by rank first
        if card1.rank.game_value < card2.rank.game_value:
            return -1
        elif card1.rank.game_value > card2.rank.game_value:
            return 1
        
        # Same rank, compare by suit
        if card1.suit.value < card2.suit.value:
            return -1
        elif card1.suit.value > card2.suit.value:
            return 1
        
        return 0
    
    # ==================== GAMEPLAY ====================
    
    def get_playable_cards(self) -> List[Card]:
        """Get all cards the current player can legally play."""
        player = self.get_current_player()
        top_card = self.get_top_card()
        
        return player.get_playable_cards(top_card, self.seven_lock)
    
    def get_playable_sets(self) -> List[List[Card]]:
        """Get all valid card combinations the current player can play."""
        player = self.get_current_player()
        top_card = self.get_top_card()
        
        return player.get_playable_sets(top_card, self.seven_lock)
    
    def can_current_player_play(self) -> bool:
        """Check if current player has any valid play."""
        player = self.get_current_player()
        top_card = self.get_top_card()
        return player.has_valid_play(top_card, self.seven_lock)
    
    def play_cards(self, cards: List[Card]) -> Tuple[bool, str]:
        """Play cards for the current player.

        Args:
            cards: List of cards to play

        Returns:
            Tuple of (success, message)
        """
        if self.phase != GamePhase.PLAYING:
            return False, "Game is not in playing phase"

        player = self.get_current_player()
        top_card = self.get_top_card()

        # Validate cards
        if not cards:
            return False, "No cards selected"

        # All cards must be same rank
        ranks = set(c.rank for c in cards)
        if len(ranks) > 1:
            return False, "All cards must have the same rank"

        # Check if cards are in player's hand or face-up (if hand is empty)
        source = None
        if player.hand:
            # Must play from hand
            for card in cards:
                if card not in player.hand:
                    return False, "Card not in hand"
            source = 'hand'
        elif player.face_up:
            # Must play from face-up
            for card in cards:
                if card not in player.face_up:
                    return False, "Card not in face-up pile"
            source = 'face_up'
        elif player.face_down:
            # Must play blind - this is handled separately
            return False, "Must play blind card"
        else:
            return False, "No cards to play"

        # Check if play is valid
        for card in cards:
            if not player.can_play_card(card, top_card, self.seven_lock):
                return False, "Invalid play - card cannot be played on top card"

        # Remove cards from appropriate source
        for card in cards:
            if source == 'hand':
                player.hand.remove(card)
            elif source == 'face_up':
                player.face_up.remove(card)

        # Check for special cards
        has_two = any(c.is_two for c in cards)
        has_ten = any(c.is_ten for c in cards)
        has_seven = any(c.is_seven for c in cards)
        
        # Handle 10 (vortex) - burns the pile
        if has_ten:
            self.face_up_pile = []  # Clear the pile
            # Cards are removed from game (not added to pile)
        
        # Handle 2 or 10 - must play again
        if has_two or has_ten:
            self.turn_state = TurnState.MUST_PLAY_AGAIN
        else:
            self.turn_state = TurnState.NORMAL
        
        # Handle 7 - next player must play <= 7
        if has_seven:
            self.seven_lock = True
            self.seven_lock_player = self.get_next_player_index()
        
        # Add non-10 cards to pile
        if not has_ten:
            self.face_up_pile.extend(cards)

        # Check for winner
        if player.is_winner():
            self.winner = player
            self.phase = GamePhase.GAME_OVER
            return True, f"{player.name} wins!"

        # If must play again, don't advance player or draw cards
        if self.turn_state == TurnState.MUST_PLAY_AGAIN:
            # Check if player has any valid play from any source
            if not player.has_any_valid_play(self.get_top_card(), self.seven_lock):
                # Can't continue, turn ends
                self.turn_state = TurnState.NORMAL
                # Reset seven_lock if this player was the locked player
                if self.seven_lock_player == self.current_player_index:
                    self.seven_lock = False
                    self.seven_lock_player = None
                self.advance_to_next_player()
                return True, "No valid cards to continue - turn ends"
            return True, "Must play another card"

        # Normal play - draw cards if playing from hand, then advance
        if source == 'hand':
            self._draw_cards_for_player(player)
        
        # Reset seven_lock if this player was the locked player
        if self.seven_lock_player == self.current_player_index:
            self.seven_lock = False
            self.seven_lock_player = None
        self.advance_to_next_player()

        return True, "Cards played successfully"
    
    def play_blind_card(self, face_down_index: int) -> Tuple[bool, str]:
        """Play a face-down card blindly.
        
        Args:
            face_down_index: Index of the face-down card to play
            
        Returns:
            Tuple of (success, message)
        """
        if self.phase != GamePhase.PLAYING:
            return False, "Game is not in playing phase"
        
        player = self.get_current_player()
        
        if not player.face_down:
            return False, "No face-down cards remaining"
        
        if face_down_index < 0 or face_down_index >= len(player.face_down):
            return False, "Invalid card index"
        
        # Get the card (but don't reveal it yet)
        card = player.face_down[face_down_index]
        top_card = self.get_top_card()
        
        # Check if card can be played
        if player.can_play_card(card, top_card, self.seven_lock):
            # Valid play - reveal and play the card
            player.remove_face_down_card(face_down_index)
            
            # Handle special cards
            has_two = card.is_two
            has_ten = card.is_ten
            has_seven = card.is_seven
            
            # Handle 10 (vortex)
            if has_ten:
                self.face_up_pile = []
            
            # Handle 2 or 10 - must play again
            if has_two or has_ten:
                self.turn_state = TurnState.MUST_PLAY_AGAIN
            else:
                self.turn_state = TurnState.NORMAL

            # Handle 7 - next player must play <= 7
            if has_seven:
                self.seven_lock = True
                self.seven_lock_player = self.get_next_player_index()

            # Add to pile (if not 10)
            if not has_ten:
                self.face_up_pile.append(card)

            # Check for winner
            if player.is_winner():
                self.winner = player
                self.phase = GamePhase.GAME_OVER
                return True, f"{player.name} wins!"

            # If must play again, check if player has valid cards
            if self.turn_state == TurnState.MUST_PLAY_AGAIN:
                # Player needs to play from hand or remaining face-down
                if not player.has_valid_play(self.get_top_card(), self.seven_lock):
                    if not player.face_down:
                        # No more face-down, must pick up
                        self._player_picks_up_pile(player)
                        return True, f"Cannot continue - picked up {len(self.face_up_pile)} cards"
                else:
                    return True, f"Played {card} - must play another card"

            # Normal play - advance player
            # Reset seven_lock if this player was the locked player
            if self.seven_lock_player == self.current_player_index:
                self.seven_lock = False
                self.seven_lock_player = None
            self.advance_to_next_player()
            return True, f"Played {card}"
        else:
            # Invalid play - card stays face-down, player picks up pile
            self._player_picks_up_pile(player)
            return True, f"Cannot play - picked up {len(self.face_up_pile)} cards"

    def _player_picks_up_pile(self, player: Player) -> None:
        """Current player picks up the face-up pile."""
        if self.face_up_pile:
            player.hand.extend(self.face_up_pile)
            self.face_up_pile = []

        self.turn_state = TurnState.NORMAL
        # Reset seven_lock if this player was the locked player
        if self.seven_lock_player == self.current_player_index:
            self.seven_lock = False
            self.seven_lock_player = None
        self.advance_to_next_player()

    def player_pick_up_pile(self) -> Tuple[bool, str]:
        """Current player picks up the pile."""
        if self.phase != GamePhase.PLAYING:
            return False, "Game is not in playing phase"

        player = self.get_current_player()
        self._player_picks_up_pile(player)
        return True, f"Picked up {len(self.face_up_pile) + len(player.hand)} cards"

    def _draw_cards_for_player(self, player: Player) -> None:
        """Draw cards for player until they have 3 in hand (or deck empty)."""
        while len(player.hand) < 3 and not self.deck.is_empty:
            card = self.deck.draw_one()
            if card:
                player.hand.append(card)
    
    def continue_play_after_special(self, cards: List[Card]) -> Tuple[bool, str]:
        """Continue playing after a 2 or 10 was played.
        
        Args:
            cards: Cards to play
            
        Returns:
            Tuple of (success, message)
        """
        if self.turn_state != TurnState.MUST_PLAY_AGAIN:
            return False, "Not required to play again"
        
        return self.play_cards(cards)
    
    def pass_after_special(self) -> Tuple[bool, str]:
        """Pass when unable to continue after a 2 or 10."""
        if self.turn_state != TurnState.MUST_PLAY_AGAIN:
            return False, "Not required to play again"

        player = self.get_current_player()
        self.turn_state = TurnState.NORMAL
        # Reset seven_lock if this player was the locked player
        if self.seven_lock_player == self.current_player_index:
            self.seven_lock = False
            self.seven_lock_player = None

        # If player was playing blind and can't continue, they pick up
        if not player.hand and not player.face_up and player.face_down:
            # Still in blind mode, but can't play - pick up
            if self.face_up_pile:
                player.hand.extend(self.face_up_pile)
                self.face_up_pile = []

        self.advance_to_next_player()
        return True, "Turn ended"

    # ==================== AI TURN ====================

    def execute_ai_turn(self) -> Tuple[bool, str]:
        """Execute the current AI player's turn.

        Returns:
            Tuple of (success, message)
        """
        player = self.get_current_player()

        if player.is_human:
            return False, "Not an AI player"

        # Check if player needs to play blind
        if not player.hand:
            if player.face_up:
                # Play from face-up
                return self._ai_play_face_up()
            elif player.face_down:
                # Play blind
                return self._ai_play_blind()
        
        # Normal play from hand
        if self.turn_state == TurnState.MUST_PLAY_AGAIN:
            # Must continue playing
            cards = player.ai_play_card(self.get_top_card(), self.seven_lock)
            if cards:
                return self.play_cards(cards)
            else:
                return self.pass_after_special()
        
        # Check if AI can play
        if self.can_current_player_play():
            cards = player.ai_play_card(self.get_top_card(), self.seven_lock)
            if cards:
                return self.play_cards(cards)
        
        # Can't play - pick up pile
        return self.player_pick_up_pile()
    
    def _ai_play_face_up(self) -> Tuple[bool, str]:
        """AI plays from face-up cards."""
        player = self.get_current_player()
        
        if not player.face_up:
            return False, "No face-up cards"
        
        # Find playable face-up cards
        top_card = self.get_top_card()
        playable = [c for c in player.face_up 
                    if player.can_play_card(c, top_card, self.seven_lock)]
        
        if playable:
            # Play the highest value card
            best_card = max(playable, key=lambda c: c.rank.game_value)
            player.remove_face_up_card(best_card)
            
            # Handle special cards
            has_two = best_card.is_two
            has_ten = best_card.is_ten
            has_seven = best_card.is_seven

            if has_ten:
                self.face_up_pile = []

            if has_two or has_ten:
                self.turn_state = TurnState.MUST_PLAY_AGAIN
            else:
                self.turn_state = TurnState.NORMAL

            # Handle 7 - next player must play <= 7
            if has_seven:
                self.seven_lock = True
                self.seven_lock_player = self.get_next_player_index()

            if not has_ten:
                self.face_up_pile.append(best_card)

            if player.is_winner():
                self.winner = player
                self.phase = GamePhase.GAME_OVER
                return True, f"{player.name} wins!"

            if self.turn_state == TurnState.MUST_PLAY_AGAIN:
                if not player.has_any_valid_play(self.get_top_card(), self.seven_lock):
                    self.turn_state = TurnState.NORMAL
                    # Reset seven_lock if this player was the locked player
                    if self.seven_lock_player == self.current_player_index:
                        self.seven_lock = False
                        self.seven_lock_player = None
                    self.advance_to_next_player()
                    return True, "Cannot continue - turn ends"
                return True, f"Played {best_card} - must play again"

            # Reset seven_lock if this player was the locked player
            if self.seven_lock_player == self.current_player_index:
                self.seven_lock = False
                self.seven_lock_player = None
            self.advance_to_next_player()
            return True, f"Played {best_card}"
        
        # Can't play - pick up
        self._player_picks_up_pile(player)
        return True, f"Cannot play - picked up {len(player.hand)} cards"
    
    def _ai_play_blind(self) -> Tuple[bool, str]:
        """AI plays a face-down card blindly."""
        player = self.get_current_player()
        
        if not player.face_down:
            return False, "No face-down cards"
        
        import random
        idx = random.randint(0, len(player.face_down) - 1)
        return self.play_blind_card(idx)
    
    # ==================== GAME STATE ====================
    
    def get_game_status(self) -> str:
        """Get current game status message."""
        if self.phase == GamePhase.SETUP:
            return "Select 3 cards to place face-up"
        elif self.phase == GamePhase.GAME_OVER:
            if self.winner:
                return f"Game Over! {self.winner.name} wins!"
            return "Game Over!"
        else:
            player = self.get_current_player()
            top_card = self.get_top_card()
            
            status_parts = [f"{player.name}'s turn"]
            
            if top_card:
                status_parts.append(f"Top card: {top_card}")
            else:
                status_parts.append("Pile is empty")
            
            if self.seven_lock:
                status_parts.append("7-lock active!")
            
            if self.turn_state == TurnState.MUST_PLAY_AGAIN:
                status_parts.append("Must play again!")
            
            return " | ".join(status_parts)
    
    def is_human_turn(self) -> bool:
        """Check if it's the human player's turn."""
        return self.get_current_player().is_human
    
    def get_player_summary(self, index: int) -> str:
        """Get summary of a player's cards."""
        if 0 <= index < len(self.players):
            return self.players[index].get_state_summary()
        return ""
