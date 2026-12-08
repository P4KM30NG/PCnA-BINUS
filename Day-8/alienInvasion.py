import random
import sys
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien

class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")

        # Fontsnya
        self.title_font = self.settings.make_font(140)
        self.big_font = self.settings.make_font(100)
        self.small_font = self.settings.make_font(48)
        
        # Create an instance to store game statistics,
        #   and create a scoreboard.
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        # Make the buttons.
        self.play_button = Button(self, "Play")
        self.again_button = Button(self, "Play Again", width=260)

        # Fonts (created once; creating fonts every frame is slow).
        self.title_font = self.settings.make_font(140)
        self.big_font = self.settings.make_font(100)
        self.small_font = self.settings.make_font(48)

        # Space background and a dark layer for the menu/overlay screens.
        self.background = self._make_background()
        self.dim_layer = pygame.Surface(self.screen.get_size(),
                                        pygame.SRCALPHA)
        self.dim_layer.fill((0, 0, 0, 150))

    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()

            if self.stats.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self._update_screen()

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks the visible button."""
        if self.stats.game_active:
            return
        button = self.again_button if self.stats.game_over else self.play_button
        if button.rect.collidepoint(mouse_pos):
            self._start_game()

    def _start_game(self):
        """Reset everything and start a new game."""
        # Reset the game settings.
        self.settings.initialize_dynamic_settings()

        # Reset the game statistics.
        self.stats.reset_stats()
        self.stats.game_active = True
        self.stats.game_over = False
        self.sb.prep_score()
        self.sb.prep_level()
        self.sb.prep_ships()

        # Get rid of any remaining aliens and bullets.
        self.aliens.empty()
        self.bullets.empty()

        # Create a new fleet and center the ship.
        self._create_fleet()
        self.ship.center_ship()
        self.ship.moving_right = False
        self.ship.moving_left = False

        # Hide the mouse cursor.
        pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE and self.stats.game_active:
            self._fire_bullet()
        elif event.key in (pygame.K_RETURN, pygame.K_p):
            if not self.stats.game_active:
                self._start_game()

    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """Update position of bullets and get rid of old bullets."""
        # Update bullet positions.
        self.bullets.update()

        # Get rid of bullets that have disappeared.
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Remove any bullets and aliens that have collided.
        collisions = pygame.sprite.groupcollide(
                self.bullets, self.aliens, True, True)

        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            # Destroy existing bullets and create new fleet.
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            # Increase level.
            self.stats.level += 1
            self.sb.prep_level()

    def _update_aliens(self):
        """
        Check if the fleet is at an edge,
          then update the positions of all aliens in the fleet.
        """
        self._check_fleet_edges()
        self.aliens.update()

        # Look for alien-ship collisions.
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # Look for aliens hitting the bottom of the screen.
        self._check_aliens_bottom()

    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            # Decrement ships_left, and update scoreboard.
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            # Show the death screen, then reset the round.
            self._show_death_screen()

            # Get rid of any remaining aliens and bullets.
            self.aliens.empty()
            self.bullets.empty()

            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()
        else:
            self.stats.game_active = False
            self.stats.game_over = True
            pygame.mouse.set_visible(True)

    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                # Treat this the same as if the ship got hit.
                self._ship_hit()
                break

    def _create_fleet(self):
        """Create the fleet of aliens."""
        # Create an alien and find the number of aliens in a row.
        # Spacing between each alien is equal to one alien width.
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        available_space_x = self.settings.screen_width - (2 * alien_width)
        number_aliens_x = available_space_x // (2 * alien_width)

        # Determine the number of rows of aliens that fit on the screen.
        ship_height = self.ship.rect.height
        available_space_y = (self.settings.screen_height -
                             (3 * alien_height) - ship_height)
        number_rows = available_space_y // (2 * alien_height)

        # Create the full fleet of aliens.
        for row_number in range(number_rows):
            for alien_number in range(number_aliens_x):
                self._create_alien(alien_number, row_number)

    def _create_alien(self, alien_number, row_number):
        """Create an alien and place it in the row."""
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        alien.x = alien_width + 2 * alien_width * alien_number
        alien.rect.x = alien.x
        alien.rect.y = alien.rect.height + 2 * alien.rect.height * row_number
        self.aliens.add(alien)

    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _make_background(self):
        """Build a starfield once (much faster than redrawing every frame)."""
        width = self.settings.screen_width
        height = self.settings.screen_height
        background = pygame.Surface((width, height))
        background.fill((5, 5, 25))
        for _ in range(250):
            x = random.randrange(width)
            y = random.randrange(height)
            radius = random.choice((1, 1, 1, 2))
            brightness = random.randint(120, 255)
            pygame.draw.circle(background, (brightness,) * 3, (x, y), radius)
        return background

    def _draw_text(self, text, font, color, center):
        """Draw text centered on a point."""
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def _draw_game(self):
        """Draw the background, ship, bullets, aliens, and scoreboard."""
        self.screen.blit(self.background, (0, 0))
        self.ship.blitme()
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.aliens.draw(self.screen)
        self.sb.show_score()

    def _show_death_screen(self):
        """Freeze the game for a moment and show a death message."""
        cx, cy = self.screen.get_rect().center
        self._draw_game()
        self.screen.blit(self.dim_layer, (0, 0))
        self._draw_text("SHIP DESTROYED", self.big_font, (255, 70, 70),
                        (cx, cy - 40))
        self._draw_text(f"Ships left: {self.stats.ships_left}",
                        self.small_font, (255, 255, 255), (cx, cy + 40))
        pygame.display.flip()
        sleep(1.5)

        # Throw away keypresses made during the pause.
        pygame.event.clear()
        self.ship.moving_right = False
        self.ship.moving_left = False

    def _draw_menu_screen(self):
        """Title screen shown before the first game."""
        cx, cy = self.screen.get_rect().center
        self.screen.blit(self.dim_layer, (0, 0))
        self._draw_text("ALIEN INVASION", self.title_font, (80, 255, 120),
                        (cx, cy - 200))
        self.play_button.draw_button()
        self._draw_text("Arrows: move     Space: shoot     Q: quit",
                        self.small_font, (255, 255, 255), (cx, cy + 100))
        self._draw_text("Click Play or press Enter", self.small_font,
                        (200, 200, 200), (cx, cy + 150))

    def _draw_game_over_screen(self):
        """Game over screen with the final score and a restart button."""
        cx, cy = self.screen.get_rect().center
        self.screen.blit(self.dim_layer, (0, 0))
        self._draw_text("GAME OVER", self.big_font, (255, 70, 70),
                        (cx, cy - 200))
        self._draw_text(f"Score: {self.stats.score:,}", self.small_font,
                        (255, 255, 255), (cx, cy - 120))
        self._draw_text(f"High score: {self.stats.high_score:,}",
                        self.small_font, (255, 220, 80), (cx, cy - 70))
        self.again_button.draw_button()
        self._draw_text("Press Enter to play again, Q to quit",
                        self.small_font, (200, 200, 200), (cx, cy + 100))

    def _update_screen(self):
        """Update images on the screen, and flip to the new screen."""
        self._draw_game()

        if not self.stats.game_active:
            if self.stats.game_over:
                self._draw_game_over_screen()
            else:
                self._draw_menu_screen()

        pygame.display.flip()

if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()