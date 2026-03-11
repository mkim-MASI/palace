# Palace Card Game

A GUI implementation of the classic card game "Palace" (also known as "Shithead" or "Karma") built with Python and Pygame.

## Installation

### Requirements
- Python 3.8+
- Pygame

### Setup Virtual Environment
```bash
# Create virtual environment (if not already done)
python3 -m venv venv

# Activate the virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install pygame
```

## How to Run

### With virtual environment activated:
```bash
python main.py
```

### Or run directly:
```bash
# On Linux/macOS:
./venv/bin/python main.py

# On Windows:
venv\Scripts\python main.py
```

## Game Rules

### Objective
Be the first player to get rid of all your cards (hand, face-up cards, and face-down cards).

### Setup
- Each player starts with **6 cards in hand** and **3 cards face-down** in front of them.
- At the start, each player chooses **3 cards from their hand** to place face-up on top of their 3 face-down cards.
- The remaining cards form a **draw stack** (face-down).
- The player with the **lowest value card** (among face-up cards) goes first.
- Play proceeds **counter-clockwise**.

### Card Values and Order
Card values from lowest to highest:
```
3 < 4 < 5 < 6 < 7 < 8 < 9 < J < Q < K < A < 2 = 10
```

Suits order (for tie-breaking, lowest to highest):
```
Clubs < Spades < Diamonds < Hearts
```

**Note:** 2s and 10s are the highest value cards and have special abilities.

### Gameplay

#### Basic Turn
1. On your turn, you must play a card from your hand that is **greater than or equal to** the top card on the face-up pile.
2. If the pile is empty, you may play any card.
3. You may play **multiple cards of the same value** at once (e.g., two 8s, three Kings).
4. After playing, draw cards from the draw stack until you have **3 cards in hand** (or until the stack is empty).

#### Cannot Play
- If you cannot play a valid card, you must **pick up the entire face-up pile**.
- Your turn ends immediately.
- You must get back down to 3 cards in hand (by playing them) before using your face-up cards.

#### Playing Face-Up Cards
- Once you have **no cards in hand**, you may start playing your **face-up cards** (the 3 cards you placed at the start).
- The same rules apply: play valid cards or pick up the pile.
- If you pick up, you must return to playing from your hand until it's empty again.

#### Playing Face-Down Cards (Blind Play)
- Once you have **no cards in hand** and **no face-up cards**, you play your **face-down cards blindly**.
- You select a face-down card without knowing its value.
- If it can be played legally, it's revealed and placed on the pile.
- If it **cannot** be played, it's returned face-down to your area (other players don't see its value), and you must **pick up the face-up pile**.
- Continue playing face-down cards until all are gone.

### Special Cards

#### 2s (Wild Card)
- A **2 can be played on ANY card**, regardless of value.
- After playing a 2, you **must play another card** (your turn continues).
- The next card can be anything (the 2 resets the pile requirement).

#### 10s (Vortex)
- Playing a **10 burns the entire pile** – the 10 and all cards beneath it are **removed from the game**.
- After playing a 10, you **must play another card** (your turn continues).
- The new card you play sets the new requirement for the next player.

#### 7s (Low Lock)
- Playing a **7 forces the next player** to play a card **≤ 7** in value.
- This means: 3, 4, 5, 6, or 7 can be played (and 2s, since they're wild).
- **10s, Aces, Kings, Queens, and Jacks CANNOT be played directly after a 7.**
- If the next player cannot play a valid card, they pick up the pile as normal.

### Winning
- The first player to get rid of **all cards** (hand, face-up, and face-down) **wins the game**.
- Play can continue to determine 2nd, 3rd place, etc., or end immediately.

### Playing Multiple Cards
- If you have multiple cards of the **same value**, you may play them all at once.
- Example: If the top card is a 5, you can play two 9s together.
- Special rules still apply:
  - Playing multiple 2s: You must still play another card after all 2s.
  - Playing a 10 in a set: The pile burns, and you must play another card.
  - Playing multiple 7s: The next player must still play ≤ 7.

## Controls

### Mouse Controls
- **Click** on cards to select/deselect them.
- **Click "Play Cards"** to play selected cards.
- **Click "Draw"** to draw cards after playing.
- **Click "Pick Up"** to pick up the pile when you cannot play.
- **Click "Pass"** when required to play another card after a 2 or 10 (if you have no valid cards).

### During Setup
- Click on cards in your hand to select 3 cards to place face-up.
- Click "Confirm Selection" when ready.

## Game Display

- **Center**: The face-up pile and draw stack.
- **Bottom**: Your hand, face-up cards, and face-down cards.
- **Top/Sides**: Opponent players with their card counts.
- **Status Bar**: Current game state and whose turn it is.

## Strategy Tips

1. **Save your 2s and 10s** for critical moments – they're powerful!
2. **Play high cards early** to avoid picking up the pile later.
3. **Use 7s strategically** to lock opponents out, especially when they have few cards.
4. **Remember what cards have been played** to make better decisions.
5. **Don't rush to go blind** – make sure the pile is low before depleting your face-up cards.

## Variants

This implementation follows the specific ruleset provided. House rules may vary!

## License

Free to use and modify.
