#!/usr/bin/env python3
"""
Palace Card Game - Main Entry Point

Run this file to start the game.
"""

import sys
from gui import run_game


def main():
    """Main entry point for Palace card game."""
    print("=" * 50)
    print("       Welcome to PALACE Card Game!")
    print("=" * 50)
    print()
    print("Starting game with 4 players (You + 3 AI)...")
    print()
    print("Controls:")
    print("  - Click cards to select them")
    print("  - Click buttons to perform actions")
    print("  - During setup: select 3 cards to place face-up")
    print("  - During play: select cards and click 'Play Cards'")
    print()
    print("See README.md for complete game rules.")
    print("=" * 50)
    print()
    
    # Default: 4 players, first player is human
    player_names = ["You", "AI 1", "AI 2", "AI 3"]
    
    try:
        winner = run_game(player_names, human_index=0)
        
        if winner:
            print()
            print("=" * 50)
            print(f"Game Over! {winner.name} wins!")
            print("=" * 50)
        else:
            print()
            print("Game quit.")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
