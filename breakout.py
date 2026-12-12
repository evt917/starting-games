import pygame
import sys
import random

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Breakout Game")

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 102, 204)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (160, 32, 240)

PADDLE_WIDTH, PADDLE_HEIGHT = 100, 10
paddle_speed = 7
BALL_RADIUS = 8

POWERUP_SIZE = 15
POWERUP_SPEED = 3
POWERUP_TYPES = ["paddle_expand", "paddle_shrink", "ball_speed_up", "ball_slow", "extra_life"]

font = pygame.font.Font(None, 36)
clock = pygame.time.Clock()

def create_bricks():
    bricks_list = []
    brick_width = WIDTH // 10
    for row in range(5):
        for col in range(10):
            brick = pygame.Rect(col * brick_width, row * 24 + 50, brick_width - 2, 20)
            powerup = random.choice([None] * 8 + [random.choice(POWERUP_TYPES)])
            bricks_list.append({"rect": brick, "powerup": powerup})
    return bricks_list

def reset_game(level=1, lives=3):
    paddle = pygame.Rect(WIDTH // 2 - PADDLE_WIDTH // 2, HEIGHT - 40, PADDLE_WIDTH, PADDLE_HEIGHT)
    ball = pygame.Rect(WIDTH // 2 - BALL_RADIUS, HEIGHT // 2 - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2)
    bricks = create_bricks()
    powerups = []
    score = 0
    ball_speed_x = 4 + level
    ball_speed_y = -4 - level
    return paddle, ball, bricks, powerups, score, ball_speed_x, ball_speed_y, lives, level

def draw_game_over(score):
    screen.fill(BLACK)
    game_over_text = font.render("GAME OVER", True, RED)
    score_text = font.render(f"Final Score: {score}", True, WHITE)
    play_again_text = font.render("Play Again", True, BLACK)
    button_rect = pygame.Rect(WIDTH // 2 - 80, HEIGHT // 2 + 40, 160, 50)
    pygame.draw.rect(screen, GREEN, button_rect)
    screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 80))
    screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 40))
    screen.blit(play_again_text, (WIDTH // 2 - play_again_text.get_width() // 2, HEIGHT // 2 + 50))
    pygame.display.flip()
    return button_rect

def game_over_screen(score):
    button_rect = draw_game_over(score)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    return
        clock.tick(30)

def draw_hearts(lives):
    for i in range(lives):
        x = 20 + i * 34
        y = 20
        pygame.draw.polygon(screen, RED, [
            (x, y + 6),
            (x + 5, y),
            (x + 10, y + 6),
            (x + 15, y),
            (x + 20, y + 6),
            (x + 10, y + 21)
        ])

paddle, ball, bricks, powerups, score, ball_speed_x, ball_speed_y, lives, level = reset_game()

while True:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and paddle.left > 0:
        paddle.x -= paddle_speed
    if keys[pygame.K_RIGHT] and paddle.right < WIDTH:
        paddle.x += paddle_speed

    ball.x += int(ball_speed_x)
    ball.y += int(ball_speed_y)

    if ball.left <= 0:
        ball.left = 0
        ball_speed_x *= -1
    if ball.right >= WIDTH:
        ball.right = WIDTH
        ball_speed_x *= -1
    if ball.top <= 0:
        ball.top = 0
        ball_speed_y *= -1
    if ball.bottom >= HEIGHT:
        lives -= 1
        if lives <= 0:
            game_over_screen(score)
            paddle, ball, bricks, powerups, score, ball_speed_x, ball_speed_y, lives, level = reset_game()
            continue
        else:
            ball.x, ball.y = WIDTH // 2 - BALL_RADIUS, HEIGHT // 2 - BALL_RADIUS
            ball_speed_x, ball_speed_y = 4 + level, -4 - level

    if ball.colliderect(paddle) and ball_speed_y > 0:
        offset = (ball.centerx - paddle.centerx) / (paddle.width / 2)
        ball_speed_x = int((4 + level) * offset * 1.5) or (1 if offset > 0 else -1)
        ball.bottom = paddle.top
        ball_speed_y *= -1

    brick_rects = [b["rect"] for b in bricks]
    hit_index = ball.collidelist(brick_rects)
    if hit_index != -1:
        hit_brick = bricks.pop(hit_index)
        if abs(ball.bottom - hit_brick["rect"].top) < 10 and ball_speed_y > 0:
            ball_speed_y *= -1
            ball.bottom = hit_brick["rect"].top
        elif abs(ball.top - hit_brick["rect"].bottom) < 10 and ball_speed_y < 0:
            ball_speed_y *= -1
            ball.top = hit_brick["rect"].bottom
        else:
            ball_speed_x *= -1
        score += 10
        if hit_brick["powerup"]:
            px = hit_brick["rect"].centerx - POWERUP_SIZE // 2
            py = hit_brick["rect"].centery - POWERUP_SIZE // 2
            powerups.append({"rect": pygame.Rect(px, py, POWERUP_SIZE, POWERUP_SIZE),
                             "type": hit_brick["powerup"]})

    for p in powerups[:]:
        p["rect"].y += POWERUP_SPEED
        if p["rect"].colliderect(paddle):
            if p["type"] == "paddle_expand":
                paddle.width = min(WIDTH, paddle.width + 30)
            elif p["type"] == "paddle_shrink":
                paddle.width = max(40, paddle.width - 30)
            elif p["type"] == "ball_speed_up":
                ball_speed_x *= 1.3
                ball_speed_y *= 1.3
            elif p["type"] == "ball_slow":
                ball_speed_x *= 0.8
                ball_speed_y *= 0.8
            elif p["type"] == "extra_life":
                lives += 1
            paddle.x = max(0, min(paddle.x, WIDTH - paddle.width))
            powerups.remove(p)
        elif p["rect"].top > HEIGHT:
            powerups.remove(p)

    pygame.draw.rect(screen, BLUE, paddle)
    pygame.draw.ellipse(screen, WHITE, ball)

    for brick in bricks:
        if brick["powerup"]:
            pygame.draw.rect(screen, BLUE, brick["rect"])
        else:
            pygame.draw.rect(screen, RED, brick["rect"])

    for p in powerups:
        if p["type"] in ["paddle_expand", "extra_life"]:
            color = YELLOW
        elif p["type"] in ["paddle_shrink", "ball_speed_up", "ball_slow"]:
            color = ORANGE
        else:
            color = PURPLE
        pygame.draw.rect(screen, color, p["rect"])

    draw_hearts(lives)
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (WIDTH - score_text.get_width() - 10, 10))

    if not bricks:
        level += 1
        bricks = create_bricks()
        ball.x, ball.y = WIDTH // 2 - BALL_RADIUS, HEIGHT // 2 - BALL_RADIUS
        ball_speed_x *= 1.1
        ball_speed_y *= 1.1

    pygame.display.flip()
    clock.tick(60)
