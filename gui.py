"""Pygame GUI for Palace card game."""

import pygame
import sys
from typing import List, Optional, Tuple, Callable
from card import Card, Rank, Suit
from game import PalaceGame, GamePhase, TurnState
from player import Player


# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
DARK_RED = (150, 30, 30)
GREEN = (50, 150, 50)
DARK_GREEN = (30, 100, 30)
BLUE = (50, 100, 200)
DARK_BLUE = (30, 60, 150)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
GOLD = (255, 215, 0)
CREAM = (255, 253, 240)
CARD_BACK_COLOR = (30, 80, 150)

# Card dimensions
CARD_WIDTH = 70
CARD_HEIGHT = 100
CARD_SPACING = 10
CARD_BORDER_RADIUS = 8

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800

# Font sizes
FONT_LARGE = 32
FONT_MEDIUM = 24
FONT_SMALL = 18


class Button:
    """A clickable button."""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, color: Tuple[int, int, int] = BLUE,
                 hover_color: Tuple[int, int, int] = DARK_BLUE,
                 disabled_color: Tuple[int, int, int] = GRAY):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.disabled_color = disabled_color
        self.enabled = True
        self.visible = True
        self.font = pygame.font.Font(None, FONT_MEDIUM)
    
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the button."""
        if not self.visible:
            return
        
        color = self.color
        if not self.enabled:
            color = self.disabled_color
        elif self.rect.collidepoint(pygame.mouse.get_pos()):
            color = self.hover_color
        
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, BLACK, self.rect, width=2, border_radius=8)
        
        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, event: pygame.event.Event) -> bool:
        """Check if button was clicked."""
        if not self.enabled or not self.visible:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


class CardRenderer:
    """Handles rendering of playing cards."""
    
    def __init__(self):
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 20)
    
    def draw_card(self, screen: pygame.Surface, card: Card, x: int, y: int,
                  face_up: bool = True, selected: bool = False,
                  scale: float = 1.0) -> pygame.Rect:
        """Draw a single card.
        
        Returns:
            The card's rectangle for collision detection
        """
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        
        rect = pygame.Rect(x, y, width, height)
        
        # Card shadow
        shadow_rect = rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(screen, BLACK, shadow_rect, border_radius=CARD_BORDER_RADIUS)
        
        # Card background
        if face_up:
            bg_color = CREAM
        else:
            bg_color = CARD_BACK_COLOR
        
        pygame.draw.rect(screen, bg_color, rect, border_radius=CARD_BORDER_RADIUS)
        pygame.draw.rect(screen, BLACK, rect, width=2, border_radius=CARD_BORDER_RADIUS)
        
        if face_up:
            self._draw_card_face(screen, card, rect, scale)
        
        # Selection highlight
        if selected:
            pygame.draw.rect(screen, GOLD, rect, width=4, border_radius=CARD_BORDER_RADIUS)
        
        return rect
    
    def _draw_card_face(self, screen: pygame.Surface, card: Card, 
                        rect: pygame.Rect, scale: float) -> None:
        """Draw the face of a card."""
        color = RED if card.is_red else BLACK
        
        # Corner rank (top-left)
        rank_text = card.display_value
        if scale >= 1.0:
            font = self.font_medium
        else:
            font = self.font_small
        
        rank_surface = font.render(rank_text, True, color)
        screen.blit(rank_surface, (rect.x + 5, rect.y + 5))
        
        # Corner suit (top-left)
        suit_surface = font.render(card.suit_symbol, True, color)
        screen.blit(suit_surface, (rect.x + 5, rect.y + 22))
        
        # Center suit (large)
        center_font = self.font_large
        center_surface = center_font.render(card.suit_symbol, True, color)
        center_rect = center_surface.get_rect(center=rect.center)
        screen.blit(center_surface, center_rect)
        
        # Corner rank (bottom-right, rotated)
        rank_bottom = font.render(rank_text, True, color)
        rotated = pygame.transform.rotate(rank_bottom, 180)
        screen.blit(rotated, (rect.right - 22, rect.bottom - 20))
        
        # Corner suit (bottom-right, rotated)
        suit_bottom = font.render(card.suit_symbol, True, color)
        rotated_suit = pygame.transform.rotate(suit_bottom, 180)
        screen.blit(rotated_suit, (rect.right - 22, rect.bottom - 40))
    
    def draw_card_back(self, screen: pygame.Surface, x: int, y: int,
                       scale: float = 1.0) -> pygame.Rect:
        """Draw the back of a card."""
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        
        rect = pygame.Rect(x, y, width, height)
        
        # Shadow
        shadow_rect = rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        pygame.draw.rect(screen, BLACK, shadow_rect, border_radius=CARD_BORDER_RADIUS)
        
        # Card back
        pygame.draw.rect(screen, CARD_BACK_COLOR, rect, border_radius=CARD_BORDER_RADIUS)
        pygame.draw.rect(screen, WHITE, rect, width=3, border_radius=CARD_BORDER_RADIUS)
        
        # Pattern
        inner_rect = rect.inflate(-10, -10)
        pygame.draw.rect(screen, DARK_BLUE, inner_rect, width=1, border_radius=CARD_BORDER_RADIUS - 2)
        
        return rect


class PalaceGUI:
    """Main GUI class for Palace game."""
    
    def __init__(self, game: PalaceGame):
        pygame.init()
        pygame.display.set_caption("Palace Card Game")
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.game = game
        self.card_renderer = CardRenderer()
        
        # Selection state
        self.selected_cards: List[Card] = []
        self.selected_face_down_index: int = -1
        
        # Buttons
        self._create_buttons()
        
        # Game messages
        self.message = ""
        self.message_time = 0
        
        # Running state
        self.running = True
        self.setup_complete = False
    
    def _create_buttons(self) -> None:
        """Create UI buttons."""
        # Buttons positioned on the right side of the screen, stacked vertically
        button_x = SCREEN_WIDTH - 180
        
        # Setup phase buttons
        self.confirm_setup_btn = Button(
            button_x, SCREEN_HEIGHT - 180, 160, 50,
            "Confirm Selection", GREEN, DARK_GREEN
        )

        # Gameplay buttons (right side, stacked)
        self.play_btn = Button(
            button_x, SCREEN_HEIGHT - 280, 160, 50,
            "Play Cards", BLUE, DARK_BLUE
        )

        self.draw_btn = Button(
            button_x, SCREEN_HEIGHT - 220, 160, 50,
            "Draw", GREEN, DARK_GREEN
        )

        self.pickup_btn = Button(
            button_x, SCREEN_HEIGHT - 280, 160, 50,
            "Pick Up Pile", RED, DARK_RED
        )

        self.pass_btn = Button(
            button_x, SCREEN_HEIGHT - 220, 160, 50,
            "Pass", GRAY, BLACK
        )

        # Continue play button (after 2 or 10)
        self.continue_btn = Button(
            button_x, SCREEN_HEIGHT - 280, 160, 50,
            "Play Again", BLUE, DARK_BLUE
        )
    
    def show_message(self, text: str, duration: int = 2000) -> None:
        """Show a temporary message."""
        self.message = text
        self.message_time = pygame.time.get_ticks() + duration
    
    def get_card_rects(self, cards: List[Card], start_x: int, start_y: int,
                       face_up: bool = True, selected_indices: List[int] = None) -> List[Tuple[Card, pygame.Rect, bool]]:
        """Get rectangles for a list of cards."""
        if selected_indices is None:
            selected_indices = []
        
        rects = []
        for i, card in enumerate(cards):
            x = start_x + i * (CARD_WIDTH + CARD_SPACING)
            selected = i in selected_indices
            rect = self.card_renderer.draw_card(self.screen, card, x, start_y, 
                                                face_up, selected)
            rects.append((card, rect, selected))
        return rects
    
    def draw_setup_phase(self) -> None:
        """Draw the setup phase UI."""
        self.screen.fill(GREEN)
        
        button_y = SCREEN_HEIGHT - 70

        # Title
        font = pygame.font.Font(None, FONT_LARGE)
        title = font.render("Select 3 Cards to Place Face-Up", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)

        # Draw player's hand
        hand_font = pygame.font.Font(None, FONT_MEDIUM)
        hand_label = hand_font.render("Your Hand:", True, WHITE)
        self.screen.blit(hand_label, (50, 100))

        hand_y = 150
        hand_x = (SCREEN_WIDTH - len(self.game.human_player.hand) * (CARD_WIDTH + CARD_SPACING)) // 2
        
        # Track which cards are selected
        selected_indices = []
        for i, card in enumerate(self.game.human_player.hand):
            if card in self.selected_cards:
                selected_indices.append(i)
        
        self.get_card_rects(self.game.human_player.hand, hand_x, hand_y, 
                           selected_indices=selected_indices)
        
        # Draw already selected face-up cards
        if self.game.human_player.face_up:
            face_up_label = hand_font.render("Face-Up Cards:", True, WHITE)
            self.screen.blit(face_up_label, (50, hand_y + CARD_HEIGHT + 30))
            
            face_up_x = (SCREEN_WIDTH - len(self.game.human_player.face_up) * (CARD_WIDTH + CARD_SPACING)) // 2
            self.get_card_rects(self.game.human_player.face_up, face_up_x, 
                               hand_y + CARD_HEIGHT + 60, face_up=True)
        
        # Draw confirm button
        self.confirm_setup_btn.enabled = len(self.selected_cards) == 3
        self.confirm_setup_btn.draw(self.screen)
        
        # Show selection count
        count_font = pygame.font.Font(None, FONT_MEDIUM)
        count_text = f"Selected: {len(self.selected_cards)}/3"
        count_surface = count_font.render(count_text, True, WHITE)
        count_rect = count_surface.get_rect(center=(SCREEN_WIDTH // 2, button_y - 30))
        self.screen.blit(count_surface, count_rect)
    
    def draw_game_phase(self) -> None:
        """Draw the main gameplay UI."""
        # Background gradient
        self.screen.fill((30, 100, 50))
        
        # Draw center area (pile and draw stack)
        self._draw_center_area()
        
        # Draw opponent players (top)
        self._draw_opponents()
        
        # Draw human player area (bottom)
        self._draw_player_area()
        
        # Draw status bar
        self._draw_status_bar()
        
        # Draw buttons
        self._draw_buttons()
        
        # Draw temporary message
        if self.message and pygame.time.get_ticks() < self.message_time:
            self._draw_message()
    
    def _draw_center_area(self) -> None:
        """Draw the center area with pile and draw stack."""
        # Pile area
        pile_x = SCREEN_WIDTH // 2 - 50
        pile_y = SCREEN_HEIGHT // 2 - 80
        
        if self.game.face_up_pile:
            # Draw top few cards of pile (stacked effect)
            cards_to_show = min(5, len(self.game.face_up_pile))
            for i in range(cards_to_show):
                card = self.game.face_up_pile[-(cards_to_show - i)]
                offset_x = i * 3
                offset_y = i * 2
                self.card_renderer.draw_card(self.screen, card, 
                                            pile_x + offset_x, pile_y + offset_y)
            
            # Card count if many cards
            if len(self.game.face_up_pile) > 5:
                font = pygame.font.Font(None, FONT_SMALL)
                count_text = font.render(f"+{len(self.game.face_up_pile) - 5}", True, WHITE)
                self.screen.blit(count_text, (pile_x + CARD_WIDTH - 20, pile_y + CARD_HEIGHT - 20))
        else:
            # Empty pile indicator
            pygame.draw.rect(self.screen, WHITE, 
                           (pile_x - 5, pile_y - 5, CARD_WIDTH + 10, CARD_HEIGHT + 10),
                           width=2, border_radius=CARD_BORDER_RADIUS + 2)
            font = pygame.font.Font(None, FONT_SMALL)
            empty_text = font.render("Empty", True, WHITE)
            text_rect = empty_text.get_rect(center=(pile_x + CARD_WIDTH // 2, pile_y + CARD_HEIGHT // 2))
            self.screen.blit(empty_text, text_rect)
        
        # Draw stack
        stack_x = SCREEN_WIDTH // 2 + 100
        stack_y = SCREEN_HEIGHT // 2 - 80
        
        # Show back of cards in stack
        self.card_renderer.draw_card_back(self.screen, stack_x, stack_y)
        
        # Card count
        font = pygame.font.Font(None, FONT_SMALL)
        count_text = font.render(f"Stack: {self.game.deck.remaining}", True, WHITE)
        self.screen.blit(count_text, (stack_x, stack_y + CARD_HEIGHT + 5))
    
    def _draw_opponents(self) -> None:
        """Draw opponent player areas."""
        font = pygame.font.Font(None, FONT_MEDIUM)
        small_font = pygame.font.Font(None, FONT_SMALL)
        
        # Position opponents at top
        opponent_y = 30
        spacing = SCREEN_WIDTH // (len(self.game.players))

        for i, player in enumerate(self.game.players):
            if player.is_human:
                continue

            x = i * spacing + 50

            # Player name
            name_color = GOLD if i == self.game.current_player_index else WHITE
            name_surface = font.render(player.name, True, name_color)
            self.screen.blit(name_surface, (x, opponent_y))

            # Card counts
            total = player.total_cards
            hand = len(player.hand)
            face_up = len(player.face_up)
            face_down = len(player.face_down)

            info_text = f"Total: {total} | Hand: {hand} | Up: {face_up} | Down: {face_down}"
            info_surface = small_font.render(info_text, True, LIGHT_GRAY)
            self.screen.blit(info_surface, (x, opponent_y + 25))

            # Draw opponent face-up cards (small)
            if player.face_up:
                face_up_y = opponent_y + 55
                face_up_x = x
                for j, card in enumerate(player.face_up):
                    self.card_renderer.draw_card(self.screen, card, 
                                                 face_up_x + j * 50, face_up_y,
                                                 face_up=True, scale=0.6)

            # Draw opponent face-down cards (backs only)
            if player.face_down:
                face_down_y = opponent_y + 55
                face_down_x = x + len(player.face_up) * 50 + 10
                for j in range(len(player.face_down)):
                    self.card_renderer.draw_card_back(self.screen,
                                                      face_down_x + j * 50, 
                                                      face_down_y, scale=0.6)

            # Highlight current player
            if i == self.game.current_player_index:
                pygame.draw.rect(self.screen, GOLD,
                               (x - 5, opponent_y - 5, 400, 120),
                               width=2, border_radius=8)

    def _draw_player_area(self) -> None:
        """Draw the human player's area."""
        player = self.game.human_player
        font = pygame.font.Font(None, FONT_MEDIUM)

        # Player name
        name_color = GOLD if self.game.current_player_index == 0 else WHITE
        name_surface = font.render(f"Your Cards:", True, name_color)
        self.screen.blit(name_surface, (50, SCREEN_HEIGHT - 320))

        # Get playable cards for highlighting
        top_card = self.game.get_top_card()
        seven_lock = self.game.seven_lock
        playable_cards = player.get_playable_cards(top_card, seven_lock)

        # Draw face-down cards (top right of player area)
        if player.face_down:
            face_down_y = SCREEN_HEIGHT - 300
            face_down_x = SCREEN_WIDTH - 50 - len(player.face_down) * (CARD_WIDTH + CARD_SPACING)
            face_down_x = max(SCREEN_WIDTH // 2, face_down_x)

            face_down_label = font.render("Face-Down (Blind):", True, WHITE)
            self.screen.blit(face_down_label, (face_down_x, face_down_y - 25))

            for i, _ in enumerate(player.face_down):
                x = face_down_x + i * (CARD_WIDTH + CARD_SPACING)
                selected = (i == self.selected_face_down_index)
                self.card_renderer.draw_card_back(self.screen, x, face_down_y)
                if selected:
                    rect = pygame.Rect(x, face_down_y, CARD_WIDTH, CARD_HEIGHT)
                    pygame.draw.rect(self.screen, GOLD, rect, width=4, border_radius=CARD_BORDER_RADIUS)

        # Draw face-up cards (centered, above hand)
        if player.face_up:
            face_up_y = SCREEN_HEIGHT - 180
            face_up_x = (SCREEN_WIDTH - len(player.face_up) * (CARD_WIDTH + CARD_SPACING)) // 2
            face_up_x = max(50, face_up_x)

            face_up_label = font.render("Face-Up:", True, WHITE)
            self.screen.blit(face_up_label, (50, face_up_y - 25))

            # Highlight playable face-up cards (if hand is empty)
            if not player.hand:
                for card in player.face_up:
                    is_playable = card in playable_cards
                    idx = player.face_up.index(card)
                    x = face_up_x + idx * (CARD_WIDTH + CARD_SPACING)
                    if is_playable and self.game.is_human_turn():
                        rect = pygame.Rect(x, face_up_y, CARD_WIDTH, CARD_HEIGHT)
                        pygame.draw.rect(self.screen, GREEN, rect, width=3, border_radius=CARD_BORDER_RADIUS)

            self.get_card_rects(player.face_up, face_up_x, face_up_y, face_up=True)

        # Draw hand (bottom row, centered)
        if player.hand:
            hand_y = SCREEN_HEIGHT - 60
            hand_x = (SCREEN_WIDTH - len(player.hand) * (CARD_WIDTH + CARD_SPACING)) // 2
            hand_x = max(50, hand_x)

            hand_label = font.render("Hand:", True, WHITE)
            self.screen.blit(hand_label, (50, hand_y - 25))

            selected_indices = []
            for i, card in enumerate(player.hand):
                if card in self.selected_cards:
                    selected_indices.append(i)

            # Highlight playable cards in hand
            for i, card in enumerate(player.hand):
                x = hand_x + i * (CARD_WIDTH + CARD_SPACING)
                is_playable = card in playable_cards and self.game.is_human_turn()
                if is_playable:
                    rect = pygame.Rect(x, hand_y, CARD_WIDTH, CARD_HEIGHT)
                    pygame.draw.rect(self.screen, GREEN, rect, width=3, border_radius=CARD_BORDER_RADIUS)

            self.get_card_rects(player.hand, hand_x, hand_y,
                               selected_indices=selected_indices)
    
    def _draw_status_bar(self) -> None:
        """Draw the status bar."""
        # Status background
        status_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 80)
        pygame.draw.rect(self.screen, (0, 50, 30), status_rect)
        pygame.draw.rect(self.screen, WHITE, status_rect, width=2)

        font = pygame.font.Font(None, FONT_MEDIUM)
        small_font = pygame.font.Font(None, FONT_SMALL)

        # Game status
        status = self.game.get_game_status()
        status_surface = font.render(status, True, WHITE)
        self.screen.blit(status_surface, (20, 15))

        # Top card info
        top_card = self.game.get_top_card()
        if top_card:
            info_text = f"Top: {top_card}"
            if self.game.seven_lock:
                info_text += " | 7-LOCK: Play ≤ 7 or 2"
            info_surface = small_font.render(info_text, True, LIGHT_GRAY)
            self.screen.blit(info_surface, (20, 45))
        else:
            info_surface = small_font.render("Pile is empty - any card can be played", True, LIGHT_GRAY)
            self.screen.blit(info_surface, (20, 45))

        # Turn state
        if self.game.turn_state == TurnState.MUST_PLAY_AGAIN:
            warn_surface = font.render("MUST PLAY AGAIN!", True, GOLD)
            self.screen.blit(warn_surface, (SCREEN_WIDTH - 300, 15))

        # Show playable card hint for human player
        if self.game.is_human_turn() and self.game.phase == GamePhase.PLAYING:
            player = self.game.human_player
            top_card = self.game.get_top_card()
            playable = player.get_playable_cards(top_card, self.game.seven_lock)
            
            if not playable:
                hint_surface = small_font.render("No playable cards - click 'Pick Up Pile'", True, RED)
                self.screen.blit(hint_surface, (SCREEN_WIDTH - 400, 45))
            elif self.game.turn_state != TurnState.MUST_PLAY_AGAIN:
                hint_surface = small_font.render(f"Playable cards highlighted in GREEN", True, LIGHT_GRAY)
                self.screen.blit(hint_surface, (SCREEN_WIDTH - 350, 45))
            
            # Show pickup hint
            hint2_surface = small_font.render("(You can always pick up the pile)", True, GRAY)
            self.screen.blit(hint2_surface, (SCREEN_WIDTH - 300, 60))
    
    def _draw_buttons(self) -> None:
        """Draw action buttons based on game state."""
        player = self.game.human_player
        can_play = self.game.can_current_player_play()
        must_play_again = self.game.turn_state == TurnState.MUST_PLAY_AGAIN

        # Determine which buttons to show
        if must_play_again:
            self.continue_btn.visible = True
            self.continue_btn.enabled = len(self.selected_cards) > 0
            self.continue_btn.draw(self.screen)

            self.pass_btn.visible = True
            self.pass_btn.enabled = True
            self.pass_btn.draw(self.screen)

            # Hide other buttons
            self.play_btn.visible = False
            self.draw_btn.visible = False
            self.pickup_btn.visible = False
        else:
            self.continue_btn.visible = False
            self.pass_btn.visible = False

            self.play_btn.visible = self.game.is_human_turn()
            self.play_btn.enabled = len(self.selected_cards) > 0 and can_play
            if self.play_btn.visible:
                self.play_btn.draw(self.screen)

            self.draw_btn.visible = False  # Removed - not needed per rules

            # Show pickup button during human turn (only if play button not shown or disabled)
            self.pickup_btn.visible = self.game.is_human_turn()
            self.pickup_btn.enabled = True
            if self.pickup_btn.visible and not self.play_btn.visible:
                self.pickup_btn.draw(self.screen)
            elif self.pickup_btn.visible and self.play_btn.visible:
                # Position pickup button below play button
                self.pickup_btn.rect.y = SCREEN_HEIGHT - 220
                self.pickup_btn.draw(self.screen)
    
    def _draw_message(self) -> None:
        """Draw temporary message overlay."""
        font = pygame.font.Font(None, FONT_LARGE)
        message_surface = font.render(self.message, True, WHITE)
        
        # Background
        bg_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        bg_rect.inflate_ip(40, 20)
        pygame.draw.rect(self.screen, (0, 0, 0), bg_rect, border_radius=8)
        pygame.draw.rect(self.screen, WHITE, bg_rect, width=2, border_radius=8)
        
        self.screen.blit(message_surface, bg_rect)
    
    def handle_setup_click(self, pos: Tuple[int, int]) -> None:
        """Handle clicks during setup phase."""
        hand_y = 150
        hand_x = (SCREEN_WIDTH - len(self.game.human_player.hand) * (CARD_WIDTH + CARD_SPACING)) // 2
        
        # Check card clicks
        for i, card in enumerate(self.game.human_player.hand):
            x = hand_x + i * (CARD_WIDTH + CARD_SPACING)
            rect = pygame.Rect(x, hand_y, CARD_WIDTH, CARD_HEIGHT)
            
            if rect.collidepoint(pos):
                if card in self.selected_cards:
                    self.selected_cards.remove(card)
                else:
                    if len(self.selected_cards) < 3:
                        self.selected_cards.append(card)
                return
    
    def handle_game_click(self, pos: Tuple[int, int]) -> None:
        """Handle clicks during gameplay."""
        player = self.game.human_player

        # Check hand card clicks first (bottom row, centered)
        if player.hand:
            hand_y = SCREEN_HEIGHT - 60
            hand_x = (SCREEN_WIDTH - len(player.hand) * (CARD_WIDTH + CARD_SPACING)) // 2
            hand_x = max(50, hand_x)

            for i, card in enumerate(player.hand):
                x = hand_x + i * (CARD_WIDTH + CARD_SPACING)
                rect = pygame.Rect(x, hand_y, CARD_WIDTH, CARD_HEIGHT)

                if rect.collidepoint(pos):
                    if card in self.selected_cards:
                        self.selected_cards.remove(card)
                    else:
                        # Check if we're adding same rank or first card
                        if not self.selected_cards:
                            self.selected_cards.append(card)
                        else:
                            # Check if same rank as selected cards
                            selected_rank = self.selected_cards[0].rank
                            if card.rank == selected_rank:
                                self.selected_cards.append(card)
                    return

        # Check face-up card clicks
        if player.face_up:
            face_up_y = SCREEN_HEIGHT - 180
            face_up_x = (SCREEN_WIDTH - len(player.face_up) * (CARD_WIDTH + CARD_SPACING)) // 2
            face_up_x = max(50, face_up_x)

            for i, card in enumerate(player.face_up):
                x = face_up_x + i * (CARD_WIDTH + CARD_SPACING)
                rect = pygame.Rect(x, face_up_y, CARD_WIDTH, CARD_HEIGHT)

                if rect.collidepoint(pos):
                    if card in self.selected_cards:
                        self.selected_cards.remove(card)
                    else:
                        # Can only play face-up cards if hand is empty
                        if not player.hand:
                            if not self.selected_cards:
                                self.selected_cards.append(card)
                            else:
                                selected_rank = self.selected_cards[0].rank
                                if card.rank == selected_rank:
                                    self.selected_cards.append(card)
                    return

        # Check face-down card clicks (for blind play)
        if not player.hand and not player.face_up and player.face_down:
            face_down_y = SCREEN_HEIGHT - 300
            face_down_x = SCREEN_WIDTH - 50 - len(player.face_down) * (CARD_WIDTH + CARD_SPACING)
            face_down_x = max(SCREEN_WIDTH // 2, face_down_x)

            for i, _ in enumerate(player.face_down):
                x = face_down_x + i * (CARD_WIDTH + CARD_SPACING)
                rect = pygame.Rect(x, face_down_y, CARD_WIDTH, CARD_HEIGHT)

                if rect.collidepoint(pos):
                    self.selected_face_down_index = i
                    return

    def handle_button_click(self, event: pygame.event.Event) -> Optional[str]:
        """Handle button clicks. Returns message to show."""
        # Setup phase
        if self.game.phase == GamePhase.SETUP:
            if self.confirm_setup_btn.is_clicked(event):
                if len(self.selected_cards) == 3:
                    self.game.human_select_face_up_cards(self.selected_cards)
                    self.game.complete_setup()
                    self.setup_complete = True
                    return "Setup complete! Game starting..."
        
        # Game phase
        elif self.game.phase == GamePhase.PLAYING:
            if self.game.turn_state == TurnState.MUST_PLAY_AGAIN:
                if self.continue_btn.is_clicked(event):
                    if self.selected_cards:
                        success, msg = self.game.continue_play_after_special(self.selected_cards)
                        self.selected_cards = []
                        return msg
                
                if self.pass_btn.is_clicked(event):
                    success, msg = self.game.pass_after_special()
                    return msg
            else:
                if self.play_btn.is_clicked(event):
                    if self.selected_cards:
                        success, msg = self.game.play_cards(self.selected_cards)
                        self.selected_cards = []
                        return msg
                
                if self.pickup_btn.is_clicked(event):
                    success, msg = self.game.player_pick_up_pile()
                    return msg
        
        return None
    
    def run(self) -> Optional[Player]:
        """Main game loop. Returns the winner when game ends."""
        while self.running:
            self.clock.tick(60)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return None

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        if self.game.phase == GamePhase.SETUP:
                            self.handle_setup_click(event.pos)
                            # Also check button clicks during setup
                            msg = self.handle_button_click(event)
                            if msg:
                                self.show_message(msg)
                        elif self.game.phase == GamePhase.PLAYING:
                            if self.game.is_human_turn():
                                self.handle_game_click(event.pos)

                            msg = self.handle_button_click(event)
                            if msg:
                                self.show_message(msg)
            
            # Handle AI turns
            if (self.game.phase == GamePhase.PLAYING and 
                not self.game.is_human_turn() and
                not self.game.winner):
                pygame.time.wait(500)  # Small delay for AI thinking
                success, msg = self.game.execute_ai_turn()
                if msg:
                    self.show_message(msg)
                self.selected_cards = []
                self.selected_face_down_index = -1
            
            # Check for game over
            if self.game.phase == GamePhase.GAME_OVER:
                self.show_message(f"{self.game.winner.name} WINS!", 5000)
                # Draw one more frame then return
                if self.game.phase == GamePhase.GAME_OVER:
                    self._draw_game_over()
                    pygame.display.flip()
                    pygame.time.wait(3000)
                    return self.game.winner
            
            # Draw
            if self.game.phase == GamePhase.SETUP:
                self.draw_setup_phase()
            else:
                self.draw_game_phase()
            
            pygame.display.flip()
        
        return None
    
    def _draw_game_over(self) -> None:
        """Draw game over screen."""
        self.screen.fill((0, 50, 30))
        
        font_large = pygame.font.Font(None, 72)
        font_medium = pygame.font.Font(None, FONT_LARGE)
        
        # Winner text
        winner_text = f"{self.game.winner.name} WINS!"
        winner_surface = font_large.render(winner_text, True, GOLD)
        winner_rect = winner_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(winner_surface, winner_rect)
        
        # Final standings
        standings_font = pygame.font.Font(None, FONT_MEDIUM)
        y_offset = SCREEN_HEIGHT // 2 + 50
        
        # Sort players by cards remaining
        sorted_players = sorted(self.game.players, key=lambda p: p.total_cards)
        
        for i, player in enumerate(sorted_players):
            color = GOLD if player == self.game.winner else WHITE
            text = f"{i+1}. {player.name}: {player.total_cards} cards remaining"
            surface = standings_font.render(text, True, color)
            rect = surface.get_rect(center=(SCREEN_WIDTH // 2, y_offset + i * 40))
            self.screen.blit(surface, rect)
        
        # Quit message
        quit_text = "Close window to exit"
        quit_surface = font_medium.render(quit_text, True, LIGHT_GRAY)
        quit_rect = quit_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(quit_surface, quit_rect)


def run_game(player_names: List[str] = None, human_index: int = 0) -> Optional[Player]:
    """Run the Palace game with GUI.
    
    Args:
        player_names: List of player names (default: ["You", "AI 1", "AI 2", "AI 3"])
        human_index: Index of human player
        
    Returns:
        The winning player, or None if game was quit
    """
    if player_names is None:
        player_names = ["You", "AI 1", "AI 2", "AI 3"]
    
    game = PalaceGame(player_names, human_index)
    gui = PalaceGUI(game)
    
    try:
        winner = gui.run()
        return winner
    finally:
        pygame.quit()


if __name__ == "__main__":
    run_game()
