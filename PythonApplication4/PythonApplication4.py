import pygame
import random
import sys
from typing import Set, Tuple

# Инициализация Pygame
pygame.init()

# Константы игры
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
CELL_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // CELL_SIZE
CENTER_POSITION = (GRID_WIDTH // 2 * CELL_SIZE, GRID_HEIGHT // 2 * CELL_SIZE)

# Цвета
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Направления
RIGHT = (CELL_SIZE, 0)
LEFT = (-CELL_SIZE, 0)
UP = (0, -CELL_SIZE)
DOWN = (0, CELL_SIZE)

# Настройка окна
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Snake Game - Record: 1')
clock = pygame.time.Clock()

# Все возможные ячейки поля
ALL_CELLS = {
    (x * CELL_SIZE, y * CELL_SIZE)
    for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)
}

# Словарь для управления направлением
DIRECTION_MAP = {
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_UP, LEFT): UP,
    (pygame.K_UP, UP): UP,
    (pygame.K_UP, DOWN): UP,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_DOWN, UP): DOWN,
    (pygame.K_DOWN, DOWN): DOWN,
    (pygame.K_LEFT, RIGHT): LEFT,
    (pygame.K_LEFT, LEFT): LEFT,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, RIGHT): RIGHT,
    (pygame.K_RIGHT, LEFT): RIGHT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}


class GameObject:
    """Base class for all game objects."""

    def __init__(self, position: Tuple[int, int] = None):
        """
        Initialize game object.

        Args:
            position: Initial position (x, y). If None - center of screen.
        """
        self.position = position if position else CENTER_POSITION
        self.body_color = None

    def draw_cell(self, surface, position: Tuple[int, int],
                  color: Tuple[int, int, int]):
        """
        Draw one cell on surface.

        Args:
            surface: Surface to draw on
            position: Cell position (x, y)
            color: Cell color
        """
        rect = pygame.Rect(position[0], position[1], CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)

    def draw(self, surface):
        """Abstract method for drawing object."""
        pass


class Apple(GameObject):
    """Apple class that appears on game field."""

    def __init__(self):
        """Initialize apple with random position."""
        super().__init__()
        self.body_color = RED
        self.randomize_position(set())

    def randomize_position(self, occupied_cells: Set[Tuple[int, int]]):
        """
        Set random position for apple, not occupied by snake.

        Args:
            occupied_cells: Set of occupied cells
        """
        free_cells = ALL_CELLS - occupied_cells
        if free_cells:
            self.position = random.choice(tuple(free_cells))

    def draw(self, surface):
        """Draw apple on game field."""
        self.draw_cell(surface, self.position, self.body_color)


class Snake(GameObject):
    """Snake class controlled by player."""

    def __init__(self):
        """Initialize snake in initial state."""
        super().__init__()
        self.body_color = GREEN
        self.reset()

    def reset(self):
        """Reset snake to initial state."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.ate_apple = False  # Флаг для отслеживания съеденного яблока

    def update_direction(self, key: int):
        """
        Update snake direction based on pressed key.

        Args:
            key: Pressed key code
        """
        new_direction = DIRECTION_MAP.get((key, self.direction))
        if new_direction:
            self.next_direction = new_direction

    def move(self):
        """Move snake in current direction."""
        # Обновляем направление
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

        # Вычисляем новую позицию головы
        head_x, head_y = self.positions[0]
        dx, dy = self.direction
        new_x = (head_x + dx) % WINDOW_WIDTH
        new_y = (head_y + dy) % WINDOW_HEIGHT

        # Добавляем новую голову
        self.positions.insert(0, (new_x, new_y))

        # Удаляем хвост только если змейка не съела яблоко
        if not self.ate_apple:
            self.positions.pop()
        else:
            # Сбрасываем флаг после увеличения
            self.ate_apple = False

    def get_head_position(self) -> Tuple[int, int]:
        """Return snake head position."""
        return self.positions[0]

    def eat_apple(self):
        """Mark that snake ate an apple and should grow."""
        self.ate_apple = True
        self.length += 1

    def check_self_collision(self) -> bool:
        """
        Check if snake head collides with body.

        Returns:
            True if collision occurred, else False
        """
        # Самоукус невозможен у короткой змейки
        if self.length < 4:
            return False
        head = self.get_head_position()
        return head in self.positions[1:]

    def draw(self, surface):
        """Draw snake on game field."""
        # Отрисовываем все сегменты змейки
        for position in self.positions:
            self.draw_cell(surface, position, self.body_color)


def handle_keys(snake: Snake) -> bool:
    """
    Handle key presses for snake control and game exit.

    Args:
        snake: Snake object

    Returns:
        True if game should continue, False if should exit
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            snake.update_direction(event.key)
    return True


def update_window_title(score: int, record: int):
    """Update window title with current score and record."""
    pygame.display.set_caption(f'Snake Game - Score: {score} | Record: {record}')


def main():
    """Main game loop."""
    snake = Snake()
    apple = Apple()

    record = 1
    game_active = True

    while game_active:
        # Handle events
        game_active = handle_keys(snake)
        if not game_active:
            break

        # Move snake
        snake.move()

        # Check apple eating
        if snake.get_head_position() == apple.position:
            snake.eat_apple()  # Используем специальный метод для увеличения
            
            # Update record
            if snake.length > record:
                record = snake.length
            update_window_title(snake.length, record)

            # Move apple to free position
            occupied_cells = set(snake.positions)
            apple.randomize_position(occupied_cells)

        # Check self-collision
        if snake.check_self_collision():
            # On self-collision reset snake
            snake.reset()
            update_window_title(snake.length, record)

        # Drawing
        screen.fill(BLACK)
        snake.draw(screen)
        apple.draw(screen)
        pygame.display.update()

        # FPS limit
        clock.tick(10)


if __name__ == '__main__':
    try:
        main()
    finally:
        pygame.quit()
