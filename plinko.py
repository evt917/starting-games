import pygame, sys, random, math
from functools import lru_cache

WIDTH, HEIGHT = 980, 720
BOARD_W, BOARD_H = 560, 520
BOARD_X = (WIDTH - BOARD_W) // 2 + 120
BOARD_Y = 80
BUCKET_HEIGHT = 80
BALL_RADIUS = 10
PEG_RADIUS = 6
FPS = 60
STARTING_CASH = 200

BOARDS = [
    {"name": "Classic", "rows": 8, "accent": (255, 209, 102)},
    {"name": "Deep",    "rows": 10, "accent": (102, 205, 255)},
    {"name": "Shallow", "rows": 6, "accent": (180, 120, 255)},
]

RELATIVE_BASE = {
    "Calm":    lambda n: [1.0 + 0.25 * abs(i - n/2) / (n/2) for i in range(n+1)],
    "Standard":lambda n: [0.6 + 1.6 * (abs(i - n/2) / (n/2)) for i in range(n+1)],
    "Risky":   lambda n: [0.3 + ( (abs(i - n/2) / (n/2)) ** 1.6 ) * (2.5 + (n/8)) for i in range(n+1)],
}

MODES = ["Calm", "Standard", "Risky"]

BG = (7, 26, 42)
PANEL = (11, 18, 32)
MUTED = (148, 163, 184)
WHITE = (230, 238, 248)
GREEN = (88, 214, 141)
RED = (255, 100, 100)
BUCKET_BG = (8, 18, 28)
BUCKET_BORDER = (31, 41, 55)

@lru_cache(None)
def binomial_probabilities(n):
    probs = []
    for k in range(n + 1):
        probs.append(math.comb(n, k) * (0.5 ** n))
    return probs

def normalize_multipliers(relative, probs):
    denom = sum(r * p for r, p in zip(relative, probs))
    if denom == 0:
        return [1.0 for _ in relative]
    return [r / denom for r in relative]

def ease_out_cubic(t):
    t -= 1
    return t * t * t + 1

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Plinko")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)
big_font = pygame.font.SysFont("Arial", 28)
huge_font = pygame.font.SysFont("Arial", 40)

cash = STARTING_CASH
bet = 10
bet_input_active = False
bet_input_str = ""
invalid_text = None
fade_text = None

selected_mode = "Standard"
is_playing = False
ball_path = []
ball_pos = None
ball_target = None
# ball_row is the index of the peg row the ball is currently at (started from 0)
ball_row = 0
ball_phase = None  # 'move' -> moving to first peg, 'bounce' -> on peg, 'deflect' -> rolling to next
ball_anim_start = 0
ball_anim_duration = 0.28
anim_start_pos = None
result_bucket = None
result_multiplier = 1.0
log_lines = []

board_index = 0
ROWS = BOARDS[board_index]["rows"]
probs = binomial_probabilities(ROWS)
mode_multipliers = {}

pegs = []
bucket_cent = []

def set_board(idx):
    global board_index, ROWS, pegs, bucket_cent, probs, mode_multipliers
    board_index = idx % len(BOARDS)
    ROWS = BOARDS[board_index]["rows"]
    pegs = generate_pegs(ROWS, BOARD_W, BOARD_H, BOARD_X, BOARD_Y)
    bucket_cent = bucket_centers(ROWS, BOARD_W, BOARD_X, BOARD_Y, BUCKET_HEIGHT)
    probs = binomial_probabilities(ROWS)
    mode_multipliers = {m: normalize_multipliers(RELATIVE_BASE[m](ROWS), probs) for m in MODES}

def set_rows(n):
    global ROWS
    n = max(5, min(10, int(n)))

    BOARDS[board_index]["rows"] = n
    set_board(board_index)

def generate_pegs(rows, board_w, board_h, board_x, board_y):
    pegs_local = []
    top_margin = 40
    vertical_spacing = (board_h - BUCKET_HEIGHT - top_margin - 20) / rows
    for row in range(rows):
        y = board_y + top_margin + row * vertical_spacing
        cols = row + 1
        for col in range(cols):
            x = board_x + (board_w / (cols + 1)) * (col + 1)
            pegs_local.append((x, y))
    return pegs_local

def bucket_centers(rows, board_w, board_x, board_y, bucket_h):
    n = rows + 1
    centers = []
    for i in range(n):
        x = board_x + (board_w / n) * (i + 0.5)
        y = board_y + BOARD_H - bucket_h / 2
        centers.append((x, y))
    return centers

set_board(0)

def log(msg):
    global log_lines
    log_lines.insert(0, msg)
    if len(log_lines) > 8:
        log_lines = log_lines[:8]

def start_round():
    global is_playing, ball_path, ball_pos, ball_row, ball_phase, anim_start_pos, ball_anim_start, ball_anim_duration, ball_target
    global result_bucket, result_multiplier, cash, fade_text, bet_input_active
    if is_playing:
        return
    if not isinstance(bet, int) or bet <= 0 or bet > cash:
        show_invalid("Invalid bet")
        return
    cash -= bet
    is_playing = True
    bet_input_active = False
    ball_path = []
    idx = 0
    for r in range(ROWS):
        choice = random.choice([0,1])
        if choice == 1:
            idx += 1
        ball_path.append(choice)
    result_bucket = idx
 
    result_multiplier = round(mode_multipliers[selected_mode][result_bucket], 2)
    start_x = BOARD_X + BOARD_W / 2
    start_y = BOARD_Y + 10
    ball_pos = [start_x, start_y]
    # initialize phased animation: move towards first peg, then bounce, then deflect
    ball_row = 0
    ball_phase = 'move'
    ball_anim_start = pygame.time.get_ticks() / 1000.0
    ball_anim_duration = 0.22
    anim_start_pos = ball_pos.copy()
    ball_target = peg_target_for_step(0, start_x, start_y)
    fade_text = None
    log(f"Round started. Bet ${bet}. Mode {selected_mode}.")

def peg_target_for_step(step, cur_x, cur_y):
    row = step
    next_row = row
    if next_row <= ROWS - 1:
        col = sum(ball_path[:row]) if row > 0 else 0
        offset = row * (row + 1) // 2
        idx = offset + col
        if 0 <= idx < len(pegs):
            x, y = pegs[idx]
        else:
            cols = row + 1
            x = BOARD_X + (BOARD_W / (cols + 1)) * (col + 1)
            y = BOARD_Y + 40 + row * ((BOARD_H - BUCKET_HEIGHT - 40 - 20) / ROWS)
    else:
        x, y = bucket_cent[result_bucket]
        y = BOARD_Y + BOARD_H - BUCKET_HEIGHT - 6
    return [x, y]

def update_ball(dt):
    global ball_pos, ball_row, ball_phase, anim_start_pos, ball_target, ball_anim_start, ball_anim_duration, is_playing, fade_text, cash
    if not is_playing or ball_pos is None or ball_phase is None:
        return
    t_now = pygame.time.get_ticks() / 1000.0
    t = (t_now - ball_anim_start) / ball_anim_duration
    # clamp
    if t < 0:
        t = 0

    # MOVE phase: approach peg
    if ball_phase == 'move':
        e = ease_out_cubic(min(1.0, t))
        sx, sy = anim_start_pos[0], anim_start_pos[1]
        tx, ty = ball_target[0], ball_target[1]
        ball_pos[0] = sx + (tx - sx) * e
        ball_pos[1] = sy + (ty - sy) * e
        if t >= 1.0:
            # landed on peg
            ball_pos[0], ball_pos[1] = ball_target[0], ball_target[1]
            ball_phase = 'bounce'
            ball_anim_start = t_now
            ball_anim_duration = 0.10
            anim_start_pos = ball_pos.copy()
        return

    # BOUNCE phase: small upward bounce on peg
    if ball_phase == 'bounce':
        bx, by = ball_target[0], ball_target[1]
        bounce_h = 16
        offset = -math.sin(min(1.0, t) * math.pi) * bounce_h
        ball_pos[0], ball_pos[1] = bx, by + offset
        if t >= 1.0:
            # prepare deflect to next peg or bucket
            ball_phase = 'deflect'
            ball_anim_start = t_now
            ball_anim_duration = 0.26
            anim_start_pos = ball_pos.copy()
            # compute next target
            next_row = ball_row + 1
            if next_row <= ROWS - 1:
                ball_target = peg_target_for_step(next_row, ball_pos[0], ball_pos[1])
            else:
                bx2, by2 = bucket_cent[result_bucket]
                ball_target = [bx2, BOARD_Y + BOARD_H - BUCKET_HEIGHT/2 - 6]
        return

    # DEFLECT phase: smooth diagonal roll to next peg/bucket
    if ball_phase == 'deflect':
        e = ease_out_cubic(min(1.0, t))
        sx, sy = anim_start_pos[0], anim_start_pos[1]
        tx, ty = ball_target[0], ball_target[1]
        # slight rolling wobble
        wobble = math.sin(min(1.0, t) * math.pi * 2) * 2
        ball_pos[0] = sx + (tx - sx) * e + wobble * (1 if tx > sx else -1)
        ball_pos[1] = sy + (ty - sy) * e
        if t >= 1.0:
            ball_pos[0], ball_pos[1] = ball_target[0], ball_target[1]
            # if target was a peg, increment row and bounce there
            if ball_row + 1 <= ROWS - 1:
                ball_row += 1
                ball_phase = 'bounce'
                ball_anim_start = t_now
                ball_anim_duration = 0.10
                anim_start_pos = ball_pos.copy()
            else:
                # arrived to bucket — keep position and let finalize handle payout
                ball_row = ROWS
                ball_phase = 'arrived'
        return

def finalize_round_if_needed():
    global is_playing, ball_pos, result_bucket, result_multiplier, fade_text, cash, bet
    if not is_playing or ball_pos is None:
        return
    bx, by = bucket_cent[result_bucket]
    target_y = BOARD_Y + BOARD_H - BUCKET_HEIGHT/2 - 6
    dx = ball_pos[0] - bx
    dy = ball_pos[1] - target_y
    if abs(dx) < 2 and abs(dy) < 2:
        payout = int(round(bet * result_multiplier))
        cash += payout
        fade_text = {"text": f"You won ${payout}!", "alpha": 255, "timer": 0.0}
        log(f"Bucket {result_bucket} landed. Multiplier x{result_multiplier:.2f}. Payout ${payout}.")
        reset_after_round()
        if cash <= 0:
            cash = 0
        return

def reset_after_round():
    global is_playing, ball_pos, ball_target, ball_row, ball_phase, ball_anim_start, anim_start_pos, result_bucket, result_multiplier
    is_playing = False
    ball_pos = None
    ball_target = None
    ball_row = 0
    ball_phase = None
    anim_start_pos = None
    ball_anim_start = 0
    result_bucket = None
    result_multiplier = 1.0

def show_invalid(text):
    global invalid_text
    invalid_text = {"text": text, "alpha": 255, "timer": 0.0}

def draw_panel():
    pygame.draw.rect(screen, PANEL, (20, 20, 320, HEIGHT - 40), border_radius=12)
    title = big_font.render("Setup", True, BOARDS[board_index]["accent"])
    screen.blit(title, (36, 30))
    cash_surf = font.render(f"Cash: ${cash}", True, WHITE)
    screen.blit(cash_surf, (36, 80))
    bet_label = font.render("Bet (click or press b):", True, MUTED)
    screen.blit(bet_label, (36, 110))
    bet_rect = pygame.Rect(36, 140, 240, 36)
    pygame.draw.rect(screen, (10, 20, 30), bet_rect, border_radius=8)
    border_col = (200, 80, 80) if bet_input_active else (20, 30, 40)
    pygame.draw.rect(screen, border_col, bet_rect, 2, border_radius=8)
    bet_text = bet_input_str if bet_input_active else str(bet)
    txt = big_font.render(bet_text, True, WHITE)
    screen.blit(txt, (bet_rect.x + 10, bet_rect.y + 4))
    mode_label = font.render("Mode:", True, MUTED)
    screen.blit(mode_label, (36, 190))
    mx = 36
    my = 220
    btn_w = 240
    btn_h = 36
    for m in MODES:
        rect = pygame.Rect(mx, my, btn_w, btn_h)
        color = (20, 50, 80) if m != selected_mode else (12, 58, 92)
        pygame.draw.rect(screen, color, rect, border_radius=8)
        border_col = BOARDS[board_index]["accent"] if m == selected_mode else (20, 30, 40)
        pygame.draw.rect(screen, border_col, rect, 2, border_radius=8)
        txt = font.render(m, True, WHITE)
        screen.blit(txt, (mx + 12, my + 8))
        my += btn_h + 8
    play_rect = pygame.Rect(36, my + 8, btn_w, 46)
    pygame.draw.rect(screen, BOARDS[board_index]["accent"], play_rect, border_radius=10)
    play_txt = big_font.render("Play", True, (8, 18, 32))
    screen.blit(play_txt, (play_rect.x + 80, play_rect.y + 6))

    rows_y = play_rect.y + play_rect.height + 12
    rows_label = font.render(f"Rows: {ROWS}", True, MUTED)
    screen.blit(rows_label, (36, rows_y))
    minus_rect = pygame.Rect(36 + 80, rows_y - 6, 28, 24)
    plus_rect = pygame.Rect(36 + 120, rows_y - 6, 28, 24)
    pygame.draw.rect(screen, (20,30,40), minus_rect, border_radius=4)
    pygame.draw.rect(screen, (20,30,40), plus_rect, border_radius=4)
    mtxt = font.render("-", True, WHITE)
    ptxt = font.render("+", True, WHITE)
    screen.blit(mtxt, (minus_rect.centerx - mtxt.get_width()/2, minus_rect.centery - mtxt.get_height()/2))
    screen.blit(ptxt, (plus_rect.centerx - ptxt.get_width()/2, plus_rect.centery - ptxt.get_height()/2))
    return bet_rect, play_rect, minus_rect, plus_rect

def draw_board():
    pygame.draw.rect(screen, (6, 20, 34), (BOARD_X, BOARD_Y, BOARD_W, BOARD_H), border_radius=8)
    for (x, y) in pegs:
        pygame.draw.circle(screen, (180, 200, 220), (int(x), int(y)), PEG_RADIUS)
    n = ROWS + 1
    bucket_w = BOARD_W / n
    for i in range(n):
        bx = BOARD_X + i * bucket_w
        rect = pygame.Rect(bx + 6, BOARD_Y + BOARD_H - BUCKET_HEIGHT + 6, bucket_w - 12, BUCKET_HEIGHT - 12)
        pygame.draw.rect(screen, BUCKET_BG, rect, border_radius=6)
        pygame.draw.rect(screen, BUCKET_BORDER, rect, 2, border_radius=6)
        mult = mode_multipliers[selected_mode][i]
        txt = font.render(f"x{mult:.2f}", True, BOARDS[board_index]["accent"])
        screen.blit(txt, (rect.centerx - txt.get_width() / 2, rect.centery - txt.get_height() / 2))
    for i in range(1, n):
        x = BOARD_X + i * bucket_w
        pygame.draw.line(screen, (20, 30, 40), (x, BOARD_Y + BOARD_H - BUCKET_HEIGHT + 6), (x, BOARD_Y + BOARD_H - 6), 2)

def draw_ball():
    if ball_pos is None:
        return
    x, y = int(ball_pos[0]), int(ball_pos[1])
    pygame.draw.circle(screen, (0,0,0,80), (x+4, y+8), BALL_RADIUS+3)
    pygame.draw.circle(screen, (220, 80, 80), (x, y), BALL_RADIUS)
    pygame.draw.circle(screen, (255, 180, 180), (x-3, y-3), 3)

def draw_fade_text(dt):

    global fade_text, invalid_text
    x = 36 + 8
    y0 = HEIGHT - 180 + 10
    lines = []
    if fade_text:
        lines.append((fade_text, GREEN))
    if invalid_text:
        lines.append((invalid_text, RED))
    for i, (msg, color) in enumerate(lines):
        txt = big_font.render(msg["text"], True, color)
        surf = pygame.Surface((txt.get_width(), txt.get_height()), pygame.SRCALPHA)
        surf.blit(txt, (0,0))
        surf.set_alpha(msg["alpha"])
        screen.blit(surf, (x, y0 + i * (txt.get_height() + 6)))
        msg["timer"] += dt
        if msg["timer"] > 0.6:
            msg["alpha"] = max(0, msg["alpha"] - int(300 * dt))
        if msg["alpha"] <= 0:
            if msg is fade_text:
                fade_text = None
            elif msg is invalid_text:
                invalid_text = None

def draw_log():
    x = 36
    y = HEIGHT - 180
    w = 320
    h = 140
    pygame.draw.rect(screen, (6, 18, 30), (x, y, w, h), border_radius=8)
    for i, line in enumerate(log_lines):
        txt = font.render(line, True, MUTED)
        screen.blit(txt, (x + 8, y + 8 + i * 16))

def draw_board_switcher():
    left_rect = pygame.Rect(BOARD_X - 44, BOARD_Y + 8, 36, 28)
    right_rect = pygame.Rect(BOARD_X + BOARD_W + 8, BOARD_Y + 8, 36, 28)
    pygame.draw.rect(screen, (12,18,28), left_rect, border_radius=6)
    pygame.draw.rect(screen, (12,18,28), right_rect, border_radius=6)
    ltxt = font.render("<", True, WHITE)
    rtxt = font.render(">", True, WHITE)
    screen.blit(ltxt, (left_rect.centerx - ltxt.get_width()/2, left_rect.centery - ltxt.get_height()/2))
    screen.blit(rtxt, (right_rect.centerx - rtxt.get_width()/2, right_rect.centery - rtxt.get_height()/2))
    name_txt = font.render(f"Board: {BOARDS[board_index]['name']}", True, MUTED)
    screen.blit(name_txt, (BOARD_X + BOARD_W/2 - name_txt.get_width()/2, BOARD_Y + 12))
    return left_rect, right_rect

def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0,0,0,200))
    screen.blit(overlay, (0,0))
    title = huge_font.render("Game Over", True, RED)
    screen.blit(title, (WIDTH/2 - title.get_width()/2, HEIGHT/2 - 120))
    sub = font.render("You ran out of money.", True, WHITE)
    screen.blit(sub, (WIDTH/2 - sub.get_width()/2, HEIGHT/2 - 60))
    btn_w, btn_h = 220, 46
    r1 = pygame.Rect(WIDTH/2 - btn_w - 12, HEIGHT/2 - 10, btn_w, btn_h)
    r2 = pygame.Rect(WIDTH/2 + 12, HEIGHT/2 - 10, btn_w, btn_h)
    pygame.draw.rect(screen, BOARDS[board_index]["accent"], r1, border_radius=10)
    pygame.draw.rect(screen, (180, 60, 60), r2, border_radius=10)
    t1 = font.render("Restart (Setup)", True, (8,18,32))
    t2 = font.render("Exit", True, (8,18,32))
    screen.blit(t1, (r1.centerx - t1.get_width()/2, r1.centery - t1.get_height()/2))
    screen.blit(t2, (r2.centerx - t2.get_width()/2, r2.centery - t2.get_height()/2))
    return r1, r2

running = True
last_time = pygame.time.get_ticks() / 1000.0
game_over = False

while running:
    now = pygame.time.get_ticks() / 1000.0
    dt = now - last_time
    last_time = now
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            if game_over:
                r_restart, r_exit = draw_game_over()
                if r_restart.collidepoint(mx, my):
                    cash = STARTING_CASH
                    bet = 10
                    bet_input_str = ""
                    bet_input_active = False
                    selected_mode = "Standard"
                    set_board(0)
                    game_over = False
                    log("Restarted game.")
                elif r_exit.collidepoint(mx, my):
                    running = False
                continue
            bet_rect, play_rect, rows_minus_rect, rows_plus_rect = draw_panel()
            left_rect, right_rect = draw_board_switcher()
            if bet_rect.collidepoint(mx, my) and not is_playing:
                bet_input_active = True
                bet_input_str = ""
            mx0, my0 = 36, 220
            btn_w, btn_h = 240, 36
            for i, m in enumerate(MODES):
                rect = pygame.Rect(mx0, my0 + i * (btn_h + 8), btn_w, btn_h)
                if rect.collidepoint(mx, my) and not is_playing:
                    selected_mode = m
                    log(f"Mode set to {selected_mode}")
            play_rect = pygame.Rect(36, my0 + len(MODES) * (btn_h + 8) + 8, btn_w, 46)
            if play_rect.collidepoint(mx, my) and not is_playing:
                if bet_input_active:
                    try:
                        val = int(bet_input_str)
                        if val < 1 or val > cash:
                            show_invalid("Invalid input")
                        else:
                            bet = val
                            bet_input_active = False
                            start_round()
                    except:
                        show_invalid("Invalid input")
                else:
                    start_round()
            if left_rect.collidepoint(mx, my) and not is_playing:
                set_board(board_index - 1)
                log(f"Switched board to {BOARDS[board_index]['name']}")
            if right_rect.collidepoint(mx, my) and not is_playing:
                set_board(board_index + 1)
                log(f"Switched board to {BOARDS[board_index]['name']}")
           
            if rows_minus_rect.collidepoint(mx, my) and not is_playing:
                set_rows(ROWS - 1)
                log(f"Rows set to {ROWS}")
            if rows_plus_rect.collidepoint(mx, my) and not is_playing:
                set_rows(ROWS + 1)
                log(f"Rows set to {ROWS}")
        elif event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_r:
                    cash = STARTING_CASH
                    bet = 10
                    bet_input_str = ""
                    bet_input_active = False
                    selected_mode = "Standard"
                    set_board(0)
                    game_over = False
                    log("Restarted game.")
                elif event.key == pygame.K_ESCAPE:
                    running = False
                continue
            if bet_input_active:
                if event.key == pygame.K_RETURN:
                    try:
                        val = int(bet_input_str)
                        if val < 1 or val > cash:
                            show_invalid("Invalid input")
                        else:
                            bet = val
                            bet_input_active = False
                    except:
                        show_invalid("Invalid input")
                elif event.key == pygame.K_BACKSPACE:
                    bet_input_str = bet_input_str[:-1]
                elif event.unicode.isdigit():
                    bet_input_str += event.unicode
                elif event.key == pygame.K_ESCAPE:
                    bet_input_active = False
                    bet_input_str = ""
            else:
                if event.key == pygame.K_b:
                    bet_input_active = True
                    bet_input_str = ""
                elif event.key == pygame.K_SPACE:
                    start_round()
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    if not is_playing:
                        bet = min(cash, bet + 1)
                elif event.key == pygame.K_MINUS or event.key == pygame.K_UNDERSCORE:
                    if not is_playing:
                        bet = max(1, bet - 1)
                elif event.key == pygame.K_LEFT and not is_playing:
                    set_board(board_index - 1)
                elif event.key == pygame.K_RIGHT and not is_playing:
                    set_board(board_index + 1)

    update_ball(dt)
    finalize_round_if_needed()
  
    if not is_playing and cash <= 0 and not game_over:
        game_over = True
        log("Game over: out of money.")

    screen.fill(BG)
    bet_rect, play_rect, rows_minus_rect, rows_plus_rect = draw_panel()
    draw_board()
    left_rect, right_rect = draw_board_switcher()
    draw_ball()
    draw_fade_text(dt)

    if game_over:
        draw_game_over()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
