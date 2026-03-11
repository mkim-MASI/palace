"""Card and Deck classes for Palace card game."""

import random
from enum import IntEnum
from typing import List, Optional, Tuple


class Suit(IntEnum):
    """Card suits ordered from lowest to highest."""
    CLUBS = 0
    SPADES = 1
    DIAMONDS = 2
    HEARTS = 3


class Rank(IntEnum):
    """Card ranks with their display values and game values.
    
    Order from lowest to highest: 3, 4, 5, 6, 7, 8, 9, J, Q, K, A, 2, 10
    """
    THREE = 0
    FOUR = 1
    FIVE = 2
    SIX = 3
    SEVEN = 4
    EIGHT = 5
    NINE = 6
    JACK = 7
    QUEEN = 8
    KING = 9
    ACE = 10
    TWO = 11  # Special wild card
    TEN = 12  # Special vortex card
    
    @property
    def display_value(self) -> str:
        """Return the display value of the rank."""
        mapping = {
            Rank.THREE: '3',
            Rank.FOUR: '4',
            Rank.FIVE: '5',
            Rank.SIX: '6',
            Rank.SEVEN: '7',
            Rank.EIGHT: '8',
            Rank.NINE: '9',
            Rank.JACK: 'J',
            Rank.QUEEN: 'Q',
            Rank.KING: 'K',
            Rank.ACE: 'A',
            Rank.TWO: '2',
            Rank.TEN: '10',
        }
        return mapping[self]
    
    @property
    def is_special(self) -> bool:
        """Check if this is a special card (2, 7, or 10)."""
        return self in (Rank.TWO, Rank.SEVEN, Rank.TEN)
    
    @property
    def is_two(self) -> bool:
        """Check if this is a 2 (wild card)."""
        return self == Rank.TWO
    
    @property
    def is_ten(self) -> bool:
        """Check if this is a 10 (vortex card)."""
        return self == Rank.TEN
    
    @property
    def is_seven(self) -> bool:
        """Check if this is a 7 (low lock card)."""
        return self == Rank.SEVEN
    
    @property
    def game_value(self) -> int:
        """Return the numeric game value for comparison.
        
        Higher number = higher value in game.
        """
        return int(self)


class Card:
    """Represents a single playing card."""
    
    def __init__(self, rank: Rank, suit: Suit):
        self.rank = rank
        self.suit = suit
    
    @property
    def display_value(self) -> str:
        """Return the display value (e.g., 'A', '7', '10')."""
        return self.rank.display_value
    
    @property
    def suit_symbol(self) -> str:
        """Return the suit symbol."""
        symbols = {
            Suit.CLUBS: '♣',
            Suit.SPADES: '♠',
            Suit.DIAMONDS: '♦',
            Suit.HEARTS: '♥',
        }
        return symbols[self.suit]
    
    @property
    def suit_name(self) -> str:
        """Return the suit name."""
        names = {
            Suit.CLUBS: 'Clubs',
            Suit.SPADES: 'Spades',
            Suit.DIAMONDS: 'Diamonds',
            Suit.HEARTS: 'Hearts',
        }
        return names[self.suit]
    
    @property
    def is_red(self) -> bool:
        """Check if the card is red (hearts or diamonds)."""
        return self.suit in (Suit.HEARTS, Suit.DIAMONDS)
    
    @property
    def is_special(self) -> bool:
        """Check if this is a special card."""
        return self.rank.is_special
    
    @property
    def is_two(self) -> bool:
        """Check if this is a 2."""
        return self.rank.is_two
    
    @property
    def is_ten(self) -> bool:
        """Check if this is a 10."""
        return self.rank.is_ten
    
    @property
    def is_seven(self) -> bool:
        """Check if this is a 7."""
        return self.rank.is_seven
    
    def compare_to(self, other: 'Card') -> int:
        """Compare this card to another.
        
        Returns:
            -1 if self < other
             0 if self == other (same rank and suit)
             1 if self > other
        """
        if self.rank.game_value < other.rank.game_value:
            return -1
        elif self.rank.game_value > other.rank.game_value:
            return 1
        else:
            # Same rank, compare suits
            if self.suit.value < other.suit.value:
                return -1
            elif self.suit.value > other.suit.value:
                return 1
            return 0
    
    def can_play_on(self, other: 'Card', seven_lock: bool = False) -> bool:
        """Check if this card can be played on top of another card.

        Args:
            other: The card on top of the pile
            seven_lock: If True, only cards <= 7 can be played (after a 7 was played)

        Returns:
            True if this card can be played on the other card
        """
        # 2s can always be played (wild card)
        if self.is_two:
            return True
        
        # Any card can be played on a 2 (2 resets the pile)
        if other.is_two:
            return True
        
        # After a 7, only cards <= 7 can be played (except 2s, handled above)
        if seven_lock:
            return self.rank.game_value <= Rank.SEVEN.game_value
        
        # Normal play: must be >= the top card
        return self.rank.game_value >= other.rank.game_value
    
    def __str__(self) -> str:
        return f"{self.display_value}{self.suit_symbol}"
    
    def __repr__(self) -> str:
        return f"Card({self.rank.name}, {self.suit.name})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Card):
            return False
        return self.rank == other.rank and self.suit == other.suit
    
    def __hash__(self) -> int:
        return hash((self.rank, self.suit))


class Deck:
    """Represents a standard 52-card deck."""
    
    def __init__(self):
        self.cards: List[Card] = []
        self.build()
    
    def build(self) -> None:
        """Build a standard 52-card deck."""
        self.cards = []
        for suit in Suit:
            for rank in Rank:
                self.cards.append(Card(rank, suit))
    
    def shuffle(self) -> None:
        """Shuffle the deck."""
        random.shuffle(self.cards)
    
    def draw(self, count: int = 1) -> List[Card]:
        """Draw cards from the deck.
        
        Args:
            count: Number of cards to draw
            
        Returns:
            List of drawn cards
        """
        drawn = []
        for _ in range(count):
            if self.cards:
                drawn.append(self.cards.pop())
        return drawn
    
    def draw_one(self) -> Optional[Card]:
        """Draw a single card from the deck."""
        if self.cards:
            return self.cards.pop()
        return None
    
    @property
    def is_empty(self) -> bool:
        """Check if the deck is empty."""
        return len(self.cards) == 0
    
    @property
    def remaining(self) -> int:
        """Return the number of cards remaining in the deck."""
        return len(self.cards)
    
    def __len__(self) -> int:
        return len(self.cards)


def create_standard_deck() -> Deck:
    """Create and shuffle a standard 52-card deck."""
    deck = Deck()
    deck.shuffle()
    return deck
