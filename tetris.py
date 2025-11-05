#!/usr/bin/env python3
"""
Beautiful Tetris Game
A colorful and modern implementation of the classic Tetris game
"""

import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
GRID_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 250

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (40, 40, 40)
LIGHT_GRAY = (200, 200, 200)
BG_COLOR = (15, 15, 35)
GRID_COLOR = (30, 30, 60)

# Tetromino colors with gradients
COLORS = [
    (0, 240, 240),    # Cyan - I
    (240, 240, 0),    # Yellow - O
    (160, 0, 240),    # Purple - T
    (0, 240, 0),      # Green - S
    (240, 0, 0),      # Red - Z
    (240, 160, 0),    # Orange - L
    (0, 0, 240),      # Blue - J
]

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[0, 1, 0], [1, 1, 1]],  # T
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]],  # Z
    [[1, 0, 0], [1, 1, 1]],  # L
    [[0, 0, 1], [1, 1, 1]],  # J
]


class Tetromino:
    """Represents a Tetris piece"""

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.type = random.randint(0, len(SHAPES) - 1)
        self.shape = SHAPES[self.type]
        self.color = COLORS[self.type]
        self.rotation = 0

    def rotate(self):
        """Rotate the tetromino 90 degrees clockwise"""
        self.shape = list(zip(*self.shape[::-1]))


class TetrisGame:
    """Main game class"""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)

        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.locked_positions = {}
        self.current_piece = None
        self.next_piece = None
        self.game_over = False
        self.paused = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_time = 0
        self.fall_speed = 0.5

        self.grid_x = (SCREEN_WIDTH - SIDEBAR_WIDTH - GRID_WIDTH * GRID_SIZE) // 2
        self.grid_y = (SCREEN_HEIGHT - GRID_HEIGHT * GRID_SIZE) // 2

        self.new_piece()
        self.next_piece = Tetromino(GRID_WIDTH // 2 - 1, 0)

    def new_piece(self):
        """Create a new tetromino"""
        if self.next_piece:
            self.current_piece = self.next_piece
            self.current_piece.x = GRID_WIDTH // 2 - 1
            self.current_piece.y = 0
        else:
            self.current_piece = Tetromino(GRID_WIDTH // 2 - 1, 0)

        self.next_piece = Tetromino(GRID_WIDTH // 2 - 1, 0)

        if not self.valid_move(self.current_piece, 0, 0):
            self.game_over = True

    def valid_move(self, piece, dx, dy):
        """Check if the move is valid"""
        for i, row in enumerate(piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    new_x = piece.x + j + dx
                    new_y = piece.y + i + dy

                    if new_x < 0 or new_x >= GRID_WIDTH or new_y >= GRID_HEIGHT:
                        return False

                    if new_y >= 0 and self.grid[new_y][new_x]:
                        return False
        return True

    def lock_piece(self):
        """Lock the current piece in place"""
        for i, row in enumerate(self.current_piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    x = self.current_piece.x + j
                    y = self.current_piece.y + i
                    if y >= 0:
                        self.grid[y][x] = self.current_piece.type + 1
                        self.locked_positions[(x, y)] = self.current_piece.color

        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        """Clear completed lines and update score"""
        lines_to_clear = []
        for i, row in enumerate(self.grid):
            if all(row):
                lines_to_clear.append(i)

        for line in lines_to_clear:
            del self.grid[line]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])

            # Update locked positions
            new_locked = {}
            for (x, y), color in self.locked_positions.items():
                if y < line:
                    new_locked[(x, y + 1)] = color
                elif y > line:
                    new_locked[(x, y)] = color
            self.locked_positions = new_locked

        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)
            self.score += [0, 100, 300, 500, 800][min(len(lines_to_clear), 4)] * self.level
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(0.1, 0.5 - (self.level - 1) * 0.05)

    def move(self, dx, dy):
        """Move the current piece"""
        if self.valid_move(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        return False

    def rotate_piece(self):
        """Rotate the current piece"""
        original_shape = self.current_piece.shape
        self.current_piece.rotate()

        if not self.valid_move(self.current_piece, 0, 0):
            # Try wall kicks
            for dx in [0, 1, -1, 2, -2]:
                if self.valid_move(self.current_piece, dx, 0):
                    self.current_piece.x += dx
                    return
            # Revert rotation
            self.current_piece.shape = original_shape

    def hard_drop(self):
        """Drop piece to the bottom instantly"""
        while self.move(0, 1):
            self.score += 2

    def draw_grid(self):
        """Draw the game grid"""
        # Draw background
        grid_surface = pygame.Surface((GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE))
        grid_surface.fill(DARK_GRAY)

        # Draw grid lines
        for i in range(GRID_HEIGHT + 1):
            pygame.draw.line(grid_surface, GRID_COLOR,
                           (0, i * GRID_SIZE),
                           (GRID_WIDTH * GRID_SIZE, i * GRID_SIZE), 1)

        for j in range(GRID_WIDTH + 1):
            pygame.draw.line(grid_surface, GRID_COLOR,
                           (j * GRID_SIZE, 0),
                           (j * GRID_SIZE, GRID_HEIGHT * GRID_SIZE), 1)

        self.screen.blit(grid_surface, (self.grid_x, self.grid_y))

        # Draw border
        pygame.draw.rect(self.screen, LIGHT_GRAY,
                        (self.grid_x - 2, self.grid_y - 2,
                         GRID_WIDTH * GRID_SIZE + 4, GRID_HEIGHT * GRID_SIZE + 4), 3)

    def draw_block(self, x, y, color, surface=None, offset_x=0, offset_y=0):
        """Draw a single block with gradient effect"""
        if surface is None:
            surface = self.screen
            pixel_x = self.grid_x + x * GRID_SIZE
            pixel_y = self.grid_y + y * GRID_SIZE
        else:
            pixel_x = offset_x + x * GRID_SIZE
            pixel_y = offset_y + y * GRID_SIZE

        # Main block
        pygame.draw.rect(surface, color,
                        (pixel_x + 1, pixel_y + 1, GRID_SIZE - 2, GRID_SIZE - 2))

        # Highlight
        highlight = tuple(min(c + 50, 255) for c in color)
        pygame.draw.rect(surface, highlight,
                        (pixel_x + 2, pixel_y + 2, GRID_SIZE - 4, 4))
        pygame.draw.rect(surface, highlight,
                        (pixel_x + 2, pixel_y + 2, 4, GRID_SIZE - 4))

        # Shadow
        shadow = tuple(max(c - 50, 0) for c in color)
        pygame.draw.rect(surface, shadow,
                        (pixel_x + GRID_SIZE - 6, pixel_y + 2, 4, GRID_SIZE - 4))
        pygame.draw.rect(surface, shadow,
                        (pixel_x + 2, pixel_y + GRID_SIZE - 6, GRID_SIZE - 4, 4))

    def draw_piece(self, piece, ghost=False):
        """Draw a tetromino"""
        for i, row in enumerate(piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    x = piece.x + j
                    y = piece.y + i
                    if y >= 0:
                        if ghost:
                            # Draw ghost piece (transparent)
                            ghost_color = tuple(c // 3 for c in piece.color)
                            pygame.draw.rect(self.screen, ghost_color,
                                           (self.grid_x + x * GRID_SIZE + 1,
                                            self.grid_y + y * GRID_SIZE + 1,
                                            GRID_SIZE - 2, GRID_SIZE - 2), 2)
                        else:
                            self.draw_block(x, y, piece.color)

    def draw_ghost_piece(self):
        """Draw ghost piece showing where it will land"""
        ghost = Tetromino(0, 0)
        ghost.x = self.current_piece.x
        ghost.y = self.current_piece.y
        ghost.shape = self.current_piece.shape
        ghost.color = self.current_piece.color

        while self.valid_move(ghost, 0, 1):
            ghost.y += 1

        self.draw_piece(ghost, ghost=True)

    def draw_locked_blocks(self):
        """Draw all locked blocks"""
        for (x, y), color in self.locked_positions.items():
            self.draw_block(x, y, color)

    def draw_next_piece(self):
        """Draw the next piece preview"""
        panel_x = self.grid_x + GRID_WIDTH * GRID_SIZE + 30
        panel_y = 100

        # Draw panel background
        pygame.draw.rect(self.screen, DARK_GRAY,
                        (panel_x - 10, panel_y - 40, 180, 180), border_radius=10)
        pygame.draw.rect(self.screen, LIGHT_GRAY,
                        (panel_x - 10, panel_y - 40, 180, 180), 3, border_radius=10)

        # Draw title
        title = self.font_small.render("NEXT", True, WHITE)
        self.screen.blit(title, (panel_x + 50, panel_y - 30))

        # Draw next piece
        temp_surface = pygame.Surface((150, 120), pygame.SRCALPHA)
        for i, row in enumerate(self.next_piece.shape):
            for j, cell in enumerate(row):
                if cell:
                    self.draw_block(j, i, self.next_piece.color, temp_surface, 30, 20)

        self.screen.blit(temp_surface, (panel_x, panel_y))

    def draw_stats(self):
        """Draw game statistics"""
        panel_x = self.grid_x + GRID_WIDTH * GRID_SIZE + 30
        panel_y = 320

        # Draw panel background
        pygame.draw.rect(self.screen, DARK_GRAY,
                        (panel_x - 10, panel_y - 10, 180, 250), border_radius=10)
        pygame.draw.rect(self.screen, LIGHT_GRAY,
                        (panel_x - 10, panel_y - 10, 180, 250), 3, border_radius=10)

        # Draw stats
        stats = [
            ("SCORE", str(self.score)),
            ("LEVEL", str(self.level)),
            ("LINES", str(self.lines_cleared))
        ]

        y_offset = panel_y
        for label, value in stats:
            label_text = self.font_small.render(label, True, LIGHT_GRAY)
            value_text = self.font_medium.render(value, True, WHITE)
            self.screen.blit(label_text, (panel_x + 10, y_offset))
            self.screen.blit(value_text, (panel_x + 10, y_offset + 25))
            y_offset += 75

    def draw_controls(self):
        """Draw control instructions"""
        controls_y = SCREEN_HEIGHT - 100
        controls = [
            "← → : Move",
            "↑ : Rotate",
            "↓ : Soft Drop",
            "SPACE : Hard Drop",
            "P : Pause"
        ]

        for i, control in enumerate(controls):
            text = self.font_small.render(control, True, LIGHT_GRAY)
            self.screen.blit(text, (20, controls_y + i * 20))

    def draw_game_over(self):
        """Draw game over screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        game_over_text = self.font_large.render("GAME OVER", True, WHITE)
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        restart_text = self.font_small.render("Press R to Restart", True, LIGHT_GRAY)

        self.screen.blit(game_over_text,
                        (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 250))
        self.screen.blit(score_text,
                        (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 320))
        self.screen.blit(restart_text,
                        (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 400))

    def draw_pause(self):
        """Draw pause screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        pause_text = self.font_large.render("PAUSED", True, WHITE)
        self.screen.blit(pause_text,
                        (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 300))

    def draw(self):
        """Draw everything"""
        self.screen.fill(BG_COLOR)

        self.draw_grid()
        self.draw_locked_blocks()

        if self.current_piece and not self.game_over:
            self.draw_ghost_piece()
            self.draw_piece(self.current_piece)

        self.draw_next_piece()
        self.draw_stats()
        self.draw_controls()

        if self.game_over:
            self.draw_game_over()
        elif self.paused:
            self.draw_pause()

        pygame.display.flip()

    def reset(self):
        """Reset the game"""
        self.__init__()

    def run(self):
        """Main game loop"""
        while True:
            self.fall_time += self.clock.get_rawtime()
            self.clock.tick(60)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and self.game_over:
                        self.reset()

                    if self.game_over:
                        continue

                    if event.key == pygame.K_p:
                        self.paused = not self.paused

                    if self.paused:
                        continue

                    if event.key == pygame.K_LEFT:
                        self.move(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.move(1, 0)
                    elif event.key == pygame.K_DOWN:
                        if self.move(0, 1):
                            self.score += 1
                    elif event.key == pygame.K_UP:
                        self.rotate_piece()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()
                        self.lock_piece()
                        self.fall_time = 0

            # Auto fall
            if not self.game_over and not self.paused:
                if self.fall_time / 1000 >= self.fall_speed:
                    self.fall_time = 0
                    if not self.move(0, 1):
                        self.lock_piece()

            self.draw()


if __name__ == "__main__":
    game = TetrisGame()
    game.run()
