"""Player class for Palace card game."""

from typing import List, Optional, Tuple, Set
from card import Card, Rank


class Player:
    """Represents a player in the Palace card game."""
    
    def __init__(self, name: str, is_human: bool = False):
        self.name = name
        self.is_human = is_human
        
        # Cards in hand (visible to player)
        self.hand: List[Card] = []
        
        # Face-up cards (visible to all)
        self.face_up: List[Card] = []
        
        # Face-down cards (hidden until used)
        self.face_down: List[Card] = []
    
    @property
    def total_cards(self) -> int:
        """Return total number of cards the player has."""
        return len(self.hand) + len(self.face_up) + len(self.face_down)
    
    @property
    def has_hand_cards(self) -> bool:
        """Check if player has cards in hand."""
        return len(self.hand) > 0
    
    @property
    def has_face_up_cards(self) -> bool:
        """Check if player has face-up cards."""
        return len(self.face_up) > 0
    
    @property
    def has_face_down_cards(self) -> bool:
        """Check if player has face-down cards."""
        return len(self.face_down) > 0
    
    def add_to_hand(self, cards: List[Card]) -> None:
        """Add cards to hand."""
        self.hand.extend(cards)
    
    def remove_from_hand(self, cards: List[Card]) -> bool:
        """Remove specific cards from hand.

        Returns:
            True if all cards were removed successfully
        """
        for card in cards:
            if card in self.hand:
                self.hand.remove(card)
            else:
                return False
        return True
    
    def add_face_up_card(self, card: Card) -> None:
        """Add a card to face-up area."""
        self.face_up.append(card)
    
    def remove_face_up_card(self, card: Card) -> bool:
        """Remove a specific card from face-up area.
        
        Returns:
            True if card was removed
        """
        if card in self.face_up:
            self.face_up.remove(card)
            return True
        return False
    
    def add_face_down_card(self, card: Card) -> None:
        """Add a card to face-down area."""
        self.face_down.append(card)
    
    def remove_face_down_card(self, index: int = 0) -> Optional[Card]:
        """Remove a face-down card by index (for blind play).
        
        Returns:
            The removed card, or None if no cards remain
        """
        if 0 <= index < len(self.face_down):
            return self.face_down.pop(index)
        return None
    
    def draw_cards(self, deck, target_count: int = 3) -> List[Card]:
        """Draw cards from deck until hand has target_count cards.

        Args:
            deck: The draw deck
            target_count: Number of cards to have in hand after drawing

        Returns:
            List of cards drawn
        """
        drawn = []
        while len(self.hand) < target_count and not deck.is_empty:
            card = deck.draw_one()
            if card:
                drawn.append(card)
                self.hand.append(card)
        return drawn
    
    def can_play_card(self, card: Card, top_card: Optional[Card], 
                      seven_lock: bool = False) -> bool:
        """Check if a card can be played given current game state.
        
        Args:
            card: The card to check
            top_card: The top card on the pile (None if pile is empty)
            seven_lock: If True, only cards <= 7 can be played
            
        Returns:
            True if the card can be played
        """
        if top_card is None:
            return True
        return card.can_play_on(top_card, seven_lock)
    
    def get_playable_cards(self, top_card: Optional[Card],
                           seven_lock: bool = False) -> List[Card]:
        """Get all cards that can currently be played.

        Args:
            top_card: The top card on the pile
            seven_lock: If True, only cards <= 7 can be played

        Returns:
            List of playable cards from hand (or face-up if hand is empty)
        """
        playable = []
        # Check hand first
        for card in self.hand:
            if self.can_play_card(card, top_card, seven_lock):
                playable.append(card)
        
        # If hand is empty, also check face-up cards
        if not self.hand:
            for card in self.face_up:
                if self.can_play_card(card, top_card, seven_lock):
                    playable.append(card)
        
        return playable
    
    def get_playable_sets(self, top_card: Optional[Card],
                          seven_lock: bool = False) -> List[List[Card]]:
        """Get all valid card combinations that can be played.
        
        This includes single cards and multiples of the same rank.
        
        Returns:
            List of lists, where each inner list is a valid play
        """
        playable = self.get_playable_cards(top_card, seven_lock)
        if not playable:
            return []
        
        # Group by rank
        rank_groups: dict[Rank, List[Card]] = {}
        for card in playable:
            if card.rank not in rank_groups:
                rank_groups[card.rank] = []
            rank_groups[card.rank].append(card)
        
        # Generate all valid combinations (1 to N cards of same rank)
        valid_sets = []
        for rank, cards in rank_groups.items():
            # Add all possible combinations (1 card, 2 cards, etc.)
            for i in range(1, len(cards) + 1):
                valid_sets.append(cards[:i])
        
        return valid_sets
    
    def has_valid_play(self, top_card: Optional[Card], 
                       seven_lock: bool = False) -> bool:
        """Check if player has any valid play from hand or pickup pile.

        Returns:
            True if player can play at least one card from effective hand
        """
        return len(self.get_playable_cards(top_card, seven_lock)) > 0
    
    def has_any_valid_play(self, top_card: Optional[Card],
                           seven_lock: bool = False) -> bool:
        """Check if player has any valid play from any source (hand, face-up, or face-down).
        
        This is used to determine if a player must continue playing after a 2 or 10.
        
        Returns:
            True if player can play at least one card from any source
        """
        # Check hand and pickup pile first
        if self.has_valid_play(top_card, seven_lock):
            return True
        
        # Check face-up cards
        if self.face_up:
            for card in self.face_up:
                if self.can_play_card(card, top_card, seven_lock):
                    return True
        
        # Check face-down cards (any card could potentially be valid)
        if self.face_down:
            # For face-down, we don't know the card value, but if there's no seven_lock
            # or if any card could potentially be >= top_card or a 2, assume possible
            # In practice, we'll let the player try and fail if needed
            if top_card is None or not seven_lock:
                return True
            # With seven_lock, face-down could still be a 2 or <= 7
            # We'll be optimistic and say it's possible
            return True
        
        return False
    
    def pick_up_pile(self, pile: List[Card]) -> None:
        """Pick up the entire face-up pile.

        Cards go to hand.
        """
        self.hand.extend(pile)
    
    def setup_phase_select_cards(self, count: int = 3) -> List[Card]:
        """Select cards to place face-up during setup phase.
        
        For AI, this selects the lowest value cards.
        For humans, this is handled by the GUI.
        
        Returns:
            List of cards to place face-up
        """
        if not self.is_human:
            # AI selects lowest value cards
            sorted_hand = sorted(self.hand, key=lambda c: c.rank.game_value)
            return sorted_hand[:count]
        return []
    
    def choose_face_down_card(self) -> Tuple[int, Optional[Card]]:
        """Choose a face-down card to play (blind).
        
        Returns:
            Tuple of (index, card) or (−1, None) if no cards
        """
        if not self.face_down:
            return -1, None
        
        if not self.is_human:
            # AI just picks randomly (it's blind anyway)
            import random
            idx = random.randint(0, len(self.face_down) - 1)
            return idx, self.face_down[idx]
        return -1, None
    
    def ai_play_card(self, top_card: Optional[Card], 
                     seven_lock: bool = False) -> Optional[List[Card]]:
        """AI logic to choose cards to play.
        
        Returns:
            List of cards to play, or None if no valid play
        """
        if self.is_human:
            return None
        
        playable_sets = self.get_playable_sets(top_card, seven_lock)
        if not playable_sets:
            return None
        
        # AI strategy:
        # 1. If we have a 10 and can play it, play it (burn the pile)
        # 2. If seven_lock, play the highest valid card
        # 3. Otherwise, play the highest value cards to get rid of them
        # 4. Save 2s for emergencies
        
        best_play = None
        best_score = -1
        
        for play_set in playable_sets:
            score = 0
            is_two = any(c.is_two for c in play_set)
            is_ten = any(c.is_ten for c in play_set)
            
            # Prefer playing 10s
            if is_ten:
                score += 100
            
            # Avoid playing 2s unless necessary
            if is_two:
                score -= 50
            
            # Prefer playing more cards
            score += len(play_set) * 10
            
            # Prefer higher value cards
            for card in play_set:
                score += card.rank.game_value
            
            if score > best_score:
                best_score = score
                best_play = play_set
        
        return best_play
    
    def ai_must_play_again(self) -> bool:
        """AI decision on whether to continue playing after 2 or 10.
        
        Returns:
            True if AI should play another card
        """
        if self.is_human:
            return False
        # AI always tries to continue if possible
        return True
    
    def is_winner(self) -> bool:
        """Check if player has won (no cards remaining)."""
        return (len(self.hand) == 0 and
                len(self.face_up) == 0 and
                len(self.face_down) == 0)

    def get_state_summary(self) -> str:
        """Get a summary of player's state."""
        parts = []
        if self.hand:
            parts.append(f"Hand: {len(self.hand)}")
        if self.face_up:
            parts.append(f"Face-up: {len(self.face_up)}")
        if self.face_down:
            parts.append(f"Face-down: {len(self.face_down)}")
        return ", ".join(parts) if parts else "EMPTY"
    
    def __str__(self) -> str:
        return f"{self.name} ({self.get_state_summary()})"
