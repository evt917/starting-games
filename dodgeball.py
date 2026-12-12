import pygame
import random

pygame.init()
display_width = 880
display_height = 600

color1 = (51, 204, 204)
color2 = (0, 0, 0)
color3 = (255, 0, 0)
white = (255, 255, 255)

display = pygame.display.set_mode((display_width, display_height))
pygame.display.set_caption("Dodgeball")
frame_rate = pygame.time.Clock()

gamer_detail = 45
gamer_movement = [display_width // 2, display_height - 2 * gamer_detail]
gamer_speed = 15

to_dodge_detail = 45
to_dodge_position1 = [random.randint(0, display_width - to_dodge_detail), 0]
to_dodge_position2 = [random.randint(0, display_width - to_dodge_detail), 0]
to_dodge_speed = 10

points = 0
high_score = 0

font = pygame.font.SysFont("calibri", 35)
big_font = pygame.font.SysFont("calibri", 60)

bonus_awarded = False

def check_for_colision(gamer_movement, enemy_pos):
    p_x, p_y = gamer_movement
    e_x, e_y = enemy_pos
    if (e_x < p_x < e_x + to_dodge_detail or e_x < p_x + gamer_detail < e_x + to_dodge_detail) and \
       (e_y < p_y < e_y + to_dodge_detail or e_y < p_y + gamer_detail < e_y + to_dodge_detail):
        return True
    return False

def between_two_balls(player, ball1, ball2):
    p_x, p_y = player
    b1_x, b1_y = ball1
    b2_x, b2_y = ball2
    p_center = p_x + gamer_detail // 2
    b1_center = b1_x + to_dodge_detail // 2
    b2_center = b2_x + to_dodge_detail // 2
    left = min(b1_center, b2_center)
    right = max(b1_center, b2_center)
    horizontally_between = left < p_center < right
    vertically_close = abs(b1_y - p_y) < 40 and abs(b2_y - p_y) < 40
    return horizontally_between and vertically_close

def play_game():
    global to_dodge_position1, to_dodge_position2, to_dodge_speed, points, bonus_awarded, gamer_movement, high_score
    gamer_movement = [display_width // 2, display_height - 2 * gamer_detail]
    to_dodge_position1 = [random.randint(0, display_width - to_dodge_detail), 0]
    to_dodge_position2 = [random.randint(0, display_width - to_dodge_detail), 0]
    to_dodge_speed = 10
    points = 0
    bonus_awarded = False
    game_over = False

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            gamer_movement[0] -= gamer_speed
        if keys[pygame.K_RIGHT]:
            gamer_movement[0] += gamer_speed

        if gamer_movement[0] < 0:
            gamer_movement[0] = 0
        elif gamer_movement[0] > display_width - gamer_detail:
            gamer_movement[0] = display_width - gamer_detail

        display.fill(color2)

        to_dodge_position1[1] += to_dodge_speed
        to_dodge_position2[1] += to_dodge_speed

        if to_dodge_position1[1] > display_height:
            to_dodge_position1 = [random.randint(0, display_width - to_dodge_detail), 0]
            points += 1
            to_dodge_speed += 0.3

        if to_dodge_position2[1] > display_height:
            to_dodge_position2 = [random.randint(0, display_width - to_dodge_detail), 0]
            points += 1
            to_dodge_speed += 0.3

        if between_two_balls(gamer_movement, to_dodge_position1, to_dodge_position2):
            if not bonus_awarded:
                points += 1
                bonus_awarded = True
        else:
            bonus_awarded = False

        if check_for_colision(gamer_movement, to_dodge_position1) or \
           check_for_colision(gamer_movement, to_dodge_position2):
            if points > high_score:
                high_score = points
            game_over = True
            break

        pygame.draw.rect(display, color3, (to_dodge_position1[0], to_dodge_position1[1], to_dodge_detail, to_dodge_detail))
        pygame.draw.rect(display, color3, (to_dodge_position2[0], to_dodge_position2[1], to_dodge_detail, to_dodge_detail))
        pygame.draw.rect(display, color1, (gamer_movement[0], gamer_movement[1], gamer_detail, gamer_detail))

        score_text = font.render("Score: {}".format(points), True, color1)
        display.blit(score_text, (10, 10))

        high_text = font.render("High: {}".format(high_score), True, color1)
        display.blit(high_text, (display_width - 150, 10))

        pygame.display.update()
        frame_rate.tick(30)

    game_over_screen(points == high_score)

def game_over_screen(new_high):
    button_w = 250
    button_h = 80
    button_x = display_width // 2 - button_w // 2
    button_y = display_height // 2 + 40

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if button_x < mx < button_x + button_w and button_y < my < button_y + button_h:
                    play_game()

        display.fill(color2)

        game_over_text = big_font.render("Final Score: {}".format(points), True, color1)
        display.blit(game_over_text, (display_width // 2 - 200, display_height // 2 - 120))

        if new_high:
            new_high_text = font.render("New High Score!", True, white)
            display.blit(new_high_text, (display_width // 2 - 120, display_height // 2 - 60))

        pygame.draw.rect(display, white, (button_x, button_y, button_w, button_h))
        play_again_text = font.render("Play Again", True, color2)
        display.blit(play_again_text, (button_x + 40, button_y + 20))

        pygame.display.update()

play_game()
