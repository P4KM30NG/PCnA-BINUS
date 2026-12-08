from pathlib import Path

import pygame

class Settings:
    """A class to store all settings for Alien Invasion."""

    def __init__(self):
        """Initialize the game's static settings."""
        # Folder that contains the game code (images/ and fonts/ live here too).
        self.base_dir = Path(__file__).resolve().parent

        # Screen settings
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (230, 230, 230)

        # Font: set font_file to a .ttf path for a custom font, e.g.
        #   self.base_dir / 'fonts' / 'YourFont.ttf'
        # or set font_name to a system font (e.g. 'consolas').
        # Leave both as None for pygame's default font.
        self.font_file = None
        self.font_name = 'consolas'

        # Image sizes (height in pixels). Your ship/alien images are scaled
        # to this height so big image files don't fill the screen.
        # Set to None to use the image's original size.
        self.ship_image_height = 80
        self.alien_image_height = 60

        # Ship settings
        self.ship_limit = 3

        # Bullet settings
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (255, 220, 80)
        self.bullets_allowed = 3

        # How quickly the game speeds up
        self.speedup_scale = 1.2
        # How quickly the alien point values increase
        self.score_scale = 1.5

        self.initialize_dynamic_settings()

    def make_font(self, size):
        """Create a font of the given size using the font settings."""
        if self.font_file:
            return pygame.font.Font(str(self.font_file), size)
        return pygame.font.SysFont(self.font_name, size)

    def initialize_dynamic_settings(self):
        """Initialize settings that change throughout the game."""
        self.ship_speed = 1.5
        self.bullet_speed = 3.0
        self.alien_speed = 1.0
        self.fleet_drop_speed = 10

        # fleet_direction of 1 represents right; -1 represents left.
        self.fleet_direction = 1

        # Scoring
        self.alien_points = 50

    def increase_speed(self):
        """Increase speed settings and alien point values."""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale
        self.fleet_drop_speed += 2

        self.alien_points = int(self.alien_points * self.score_scale)