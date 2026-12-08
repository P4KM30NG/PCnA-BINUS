import pygame
from pygame.sprite import Sprite

class Alien(Sprite):
    """A class to represent a single alien in the fleet."""

    _image = None  # loaded and scaled once, shared by every instance

    def __init__(self, ai_game):
        """Initialize the alien and set its starting position."""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        # Load and scale the image only the first time.
        if Alien._image is None:
            image = pygame.image.load(
                str(self.settings.base_dir / 'images' / 'alien.bmp')) #Base dir itu directory file.py nya ini
            target_height = self.settings.alien_image_height
            if target_height:
                scale = target_height / image.get_height()
                image = pygame.transform.smoothscale(
                    image, (int(image.get_width() * scale), target_height))
            Alien._image = image.convert_alpha()
        self.image = Alien._image
        self.rect = self.image.get_rect()

        # Start each new alien near the top left of the screen.
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        # Store the alien's exact horizontal position.
        self.x = float(self.rect.x)

    def check_edges(self):
        """Return True if alien is at edge of screen."""
        screen_rect = self.screen.get_rect()
        if self.rect.right >= screen_rect.right or self.rect.left <= 0:
            return True

    def update(self):
        """Move the alien right or left."""
        self.x += (self.settings.alien_speed *
                        self.settings.fleet_direction)
        self.rect.x = self.x