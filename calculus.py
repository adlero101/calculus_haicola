# snake_calculus_fixed.py
# ------------------------------------------------------------
# Snake Game with Proper Derivative Integration
# - Speed scales via clock.tick (NOT spatial jump)
# - Glow at stationary points (f' ≈ 0)
# - Background tint based on concavity (sign of f'')
# ------------------------------------------------------------

import pygame
import random

# ----------------------------
# Game configuration
# ----------------------------
GAME_WIDTH, GAME_HEIGHT = 600, 400
BASE_SPEED = 5
SPACE_SIZE = 20
BODY_PARTS = 2

SNAKE_COLOR = (0, 255, 0)
FOOD_COLOR = (255, 0, 150)
GRID_COLOR = (0, 255, 255)

direction = "right"

# ----------------------------
# Calculus Functions
# ----------------------------

def f(x):
    return x**3 - 6*x**2 + 9*x

def df(x):
    return 3*x**2 - 12*x + 9

def ddf(x):
    return 6*x - 12

# ----------------------------
# Snake Class
# ----------------------------

class Snake:
    def __init__(self):
        self.coordinates = [[100 - i * SPACE_SIZE, 100] for i in range(BODY_PARTS)]

    def move(self):
        global direction

        x, y = self.coordinates[0]

        dx, dy = {
            "up": (0, -SPACE_SIZE),
            "down": (0, SPACE_SIZE),
            "left": (-SPACE_SIZE, 0),
            "right": (SPACE_SIZE, 0)
        }[direction]

        self.coordinates.insert(0, [x + dx, y + dy])
        self.coordinates.pop()

    def grow(self):
        self.coordinates.append(self.coordinates[-1])

# ----------------------------
# Food Class
# ----------------------------

class Food:
    def __init__(self):
        self.x = random.randrange(0, GAME_WIDTH, SPACE_SIZE)
        self.y = random.randrange(0, GAME_HEIGHT, SPACE_SIZE)

# ----------------------------
# Direction Handling
# ----------------------------

def change_direction(new_dir):
    global direction
    opposites = {"up": "down", "down": "up", "left": "right", "right": "left"}

    if new_dir and opposites[direction] != new_dir:
        direction = new_dir

# ----------------------------
# Collision Detection
# ----------------------------

def check_collision(snake):
    head = snake.coordinates[0]

    if head[0] < 0 or head[0] >= GAME_WIDTH or head[1] < 0 or head[1] >= GAME_HEIGHT:
        return True

    if head in snake.coordinates[1:]:
        return True

    return False

# ----------------------------
# Start Screen
# ----------------------------

def start_screen(screen):
    title_font = pygame.font.SysFont("Arial", 40)
    small_font = pygame.font.SysFont("Arial", 25)

    while True:
        screen.fill((10, 10, 10))

        title = title_font.render("CALCULUS SNAKE", True, (0, 255, 0))
        prompt = small_font.render("Press SPACE to Start", True, (0, 255, 255))

        screen.blit(title, (GAME_WIDTH // 2 - title.get_width() // 2, 120))
        screen.blit(prompt, (GAME_WIDTH // 2 - prompt.get_width() // 2, 200))

        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return False
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                return True

# ----------------------------
# Game Over Screen
# ----------------------------

def game_over_screen(screen):
    title_font = pygame.font.SysFont("Arial", 40)
    small_font = pygame.font.SysFont("Arial", 25)

    while True:
        screen.fill((10, 10, 10))

        over = title_font.render("GAME OVER", True, (255, 0 , 150))
        prompt = small_font.render("Press R to Restart or Q to Quit", True, (0, 255, 0))

        screen.blit(over, (GAME_WIDTH // 2 - over.get_width() // 2, 120))
        screen.blit(prompt, (GAME_WIDTH // 2 - prompt.get_width() // 2, 200))

        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "quit"
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_r:
                    return "restart"
                if e.key == pygame.K_q:
                    return "quit"

# ----------------------------
# Main Game Loop
# ----------------------------

def run_game():
    global direction

    pygame.init()
    screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
    clock = pygame.time.Clock()

    if not start_screen(screen):
        pygame.quit()
        return

    while True:
        direction = "right"
        snake = Snake()
        food = Food()
        running = True

        while running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                elif e.type == pygame.KEYDOWN:
                    keys = {
                        pygame.K_UP: "up",
                        pygame.K_DOWN: "down",
                        pygame.K_LEFT: "left",
                        pygame.K_RIGHT: "right"
                    }
                    change_direction(keys.get(e.key))

            snake.move()

            if check_collision(snake):
                break

            if snake.coordinates[0] == [food.x, food.y]:
                snake.grow()
                food = Food()

            # ---------------------------------
            # Concavity-based background
            # ---------------------------------
            head_x = snake.coordinates[0][0]
            math_x = head_x / 50

            if ddf(math_x) > 0:
                screen.fill((20, 0, 40))  # concave up
            else:
                screen.fill((40, 0, 0))   # concave down

            # Draw grid
            for x in range(0, GAME_WIDTH, SPACE_SIZE):
                pygame.draw.line(screen, GRID_COLOR, (x, 0), (x, GAME_HEIGHT))
            for y in range(0, GAME_HEIGHT, SPACE_SIZE):
                pygame.draw.line(screen, GRID_COLOR, (0, y), (GAME_WIDTH, y))

            # Draw snake with stationary glow
            for x, y in snake.coordinates:
                math_x = x / 50
                if abs(df(math_x)) < 0.5:
                    color = (255, 215, 0)  # critical point glow
                else:
                    color = SNAKE_COLOR

                pygame.draw.rect(screen, color, (x, y, SPACE_SIZE, SPACE_SIZE))

            pygame.draw.rect(screen, FOOD_COLOR, (food.x, food.y, SPACE_SIZE, SPACE_SIZE))

            pygame.display.flip()

            # ---------------------------------
            # Proper derivative-based speed
            # ---------------------------------
            slope = abs(df(math_x))
            speed_multiplier = max(1, min(5, slope))
            clock.tick(BASE_SPEED * speed_multiplier)

        action = game_over_screen(screen)
        if action == "quit":
            break

    pygame.quit()

# ----------------------------
# Run
# ----------------------------

if __name__ == "__main__":
    run_game()