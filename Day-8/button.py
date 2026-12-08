import pygame.font

class Button:
    """A class to build buttons for the game."""

    def __init__(self, ai_game, msg, width=200):
        """Initialize button attributes."""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # Button colors (change button_color to recolor the button).
        self.button_color = (60, 60, 70)
        self.text_color = (255, 255, 255)
        self.font = ai_game.small_font

        # Render the text first (transparent background), then size the
        # button to fit it so the text can never stick out.
        self.msg_image = self.font.render(msg, True, self.text_color)
        self.msg_image_rect = self.msg_image.get_rect()

        self.width = max(width, self.msg_image_rect.width + 40)
        self.height = self.msg_image_rect.height + 20

        # Build the button's rect object and center it.
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center
        self.msg_image_rect.center = self.rect.center

    def draw_button(self):
        """Draw the blank button and then the message."""
        self.screen.fill(self.button_color, self.rect)
        self.screen.blit(self.msg_image, self.msg_image_rect)