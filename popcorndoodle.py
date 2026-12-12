import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 600, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Popcorn Doodle")

FONT = pygame.font.SysFont("arial", 24)

WHITE = (255, 255, 255)
RED = (255, 80, 80)
BLUE = (80, 80, 255)
GREEN = (80, 255, 80)
YELLOW = (255, 255, 80)
PINK = (255, 180, 220)
BLACK = (0, 0, 0)
GRAY = (180, 180, 180)

def draw_text(surface, text, x, y, color=WHITE):
    img = FONT.render(text, True, color)
    surface.blit(img, (x, y))

class Player:
    def __init__(self, role):
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.speed = 4
        self.radius = 12
        self.lives = 3
        self.role = role
        self.invuln = 0
        self.shield = 0
        self.ability_cd = 0
        self.eating = []

    def update(self, keys):
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < HEIGHT:
            self.y += self.speed
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH:
            self.x += self.speed

        if self.invuln > 0:
            self.invuln -= 1
        if self.shield > 0:
            self.shield -= 1
        if self.ability_cd > 0:
            self.ability_cd -= 1

        new_eating = []
        for b in self.eating:
            dx = self.x - b.x
            dy = self.y - b.y
            dist = math.hypot(dx, dy)
            if dist < 6:
                self.lives = min(3, self.lives + 0.5)
                continue
            pull = 0.03 + 0.002 * (100 - min(dist, 100))
            if pull > 0.12:
                pull = 0.12
            b.x += dx * pull
            b.y += dy * pull
            new_eating.append(b)
        self.eating = new_eating

    def activate(self, bullets, current=None):
        if self.ability_cd > 0:
            return
        if self.role == "healer":
            self.ability_cd = 480
            if current is not None and getattr(current, "allow_eating", True) is False:
                return
            for b in bullets[:]:
                if math.hypot(b.x - self.x, b.y - self.y) <= 100:
                    b.color = BLUE
                    b.vx = 0
                    b.vy = 0
                    b.radius = max(b.radius, 7)
                    self.eating.append(b)
                    bullets.remove(b)
        else:
            self.ability_cd = 770
            self.shield = 300

    def draw(self, win):
        color = BLUE if self.role == "shield" else GREEN
        pygame.draw.circle(win, color, (self.x, self.y), self.radius)
        if self.shield > 0:
            pygame.draw.circle(win, WHITE, (self.x, self.y), self.radius + 30, 2)
        for b in self.eating:
            pygame.draw.line(win, (150, 150, 255), (self.x, self.y), (int(b.x), int(b.y)), 1)
            pygame.draw.circle(win, b.color, (int(b.x), int(b.y)), b.radius)
            pygame.draw.circle(win, WHITE, (int(b.x), int(b.y)), b.radius, 1)

class Bullet:
    def __init__(self, x, y, vx, vy, speed):
        self.x = x
        self.y = y
        self.vx = vx * speed
        self.vy = vy * speed
        self.radius = 6
        self.color = RED
        self.attracted = False

    def update(self):
        if not self.attracted:
            self.x += self.vx
            self.y += self.vy

    def draw(self, win):
        pygame.draw.circle(win, self.color, (int(self.x), int(self.y)), self.radius)

    def offscreen(self):
        return self.x < -20 or self.x > WIDTH + 20 or self.y < -20 or self.y > HEIGHT + 20

class Powerup:
    def __init__(self):
        self.x = random.randint(40, WIDTH - 40)
        self.y = random.randint(40, HEIGHT - 40)
        self.size = 20
        self.type = random.choice(["slow", "speed", "shield", "heal", "ghost", "delay"])

    def draw(self, win):
        pygame.draw.rect(win, YELLOW, (self.x, self.y, self.size, self.size))

    def collide(self, player):
        return abs(player.x - (self.x + 10)) < 20 and abs(player.y - (self.y + 10)) < 20


def point_line_distance(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def draw_translucent_polygon(win, points, color):
    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.polygon(surf, color, points)
    win.blit(surf, (0, 0))

class AttackPattern:
    def __init__(self, difficulty, telegraph=40, duration=None):
        self.timer = 0
        self.telegraph = telegraph
        self.difficulty = difficulty
        self.duration = telegraph + (duration if duration is not None else 240 + difficulty * 10)
        self.active = False
        self.allow_eating = True
        self.telegraph_radius = 80

    def finished(self):
        return self.timer >= self.duration

    def draw(self, win):
        pass

class RadialBurst(AttackPattern):
    def __init__(self, difficulty):
        telegraph = max(30, 90 - difficulty * 5)
        super().__init__(difficulty, telegraph=telegraph, duration=260 + difficulty * 10)
        self.telegraph_radius = 140
        self.safe_angle = 2 * math.pi * 0.16
        self.start_angle = random.uniform(0, 2 * math.pi)
        self.damage_timer = 0

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True

    def _sector_polygon(self, start, end, radius, steps=40):
        center = (WIDTH // 2, HEIGHT // 2)
        points = [center]
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            points.append((center[0] + math.cos(angle) * radius, center[1] + math.sin(angle) * radius))
        return points

    def draw(self, win):
        center = (WIDTH // 2, HEIGHT // 2)
        unsafe_start = self.start_angle + self.safe_angle
        unsafe_end = self.start_angle + 2 * math.pi
        if self.timer < self.telegraph:
            draw_translucent_polygon(win, [(0, 0), (WIDTH, 0), (WIDTH, HEIGHT), (0, HEIGHT)], (0, 0, 0, 140))
            unsafe_polygon = self._sector_polygon(unsafe_start, unsafe_end, 800)
            draw_translucent_polygon(win, unsafe_polygon, (255, 100, 100, 180))
            pygame.draw.circle(win, PINK, center, 28, 4)
            pygame.draw.circle(win, WHITE, center, 12)
            return
        unsafe_polygon = self._sector_polygon(unsafe_start, unsafe_end, 800)
        pygame.draw.polygon(win, RED, unsafe_polygon)
        pygame.draw.circle(win, PINK, center, 28, 4)
        pygame.draw.circle(win, WHITE, center, 12)

    def check_collision(self, player):
        if self.timer < self.telegraph:
            return False
        player_angle = math.atan2(player.y - HEIGHT // 2, player.x - WIDTH // 2)
        if player_angle < 0:
            player_angle += 2 * math.pi
        dist = math.hypot(player.x - WIDTH // 2, player.y - HEIGHT // 2)
        if dist > 800 or dist < 18:
            return False
        start = self.start_angle % (2 * math.pi)
        relative = (player_angle - start) % (2 * math.pi)
        return relative >= self.safe_angle

    def handle_damage(self, player):
        if self.check_collision(player):
            self.damage_timer += 1
            if self.damage_timer == 1:
                player.lives -= 1
                player.lives = max(0, player.lives)
                player.invuln = 60
                if player.lives <= 0:
                    return True
            elif self.damage_timer % 120 == 0:
                player.lives -= 1
                player.lives = max(0, player.lives)
                player.invuln = 60
                if player.lives <= 0:
                    return True
        else:
            self.damage_timer = 0
        return False

class SpiralStream(AttackPattern):
    def __init__(self, difficulty):
        super().__init__(difficulty, telegraph=35, duration=230 + difficulty * 8)
        self.angle = 0
        self.interval = max(4, 8 - difficulty // 2)
        self.telegraph_radius = 90

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True
        self.angle += 0.11 + self.difficulty * 0.005
        if (self.timer - self.telegraph) % self.interval == 0:
            bullets.append(Bullet(WIDTH // 2, HEIGHT // 2, math.cos(self.angle), math.sin(self.angle), 3 + self.difficulty * 0.2))

class TargetShots(AttackPattern):
    def __init__(self, difficulty):
        super().__init__(difficulty, telegraph=40, duration=240 + difficulty * 8)
        self.interval = max(20, 30 - difficulty * 2)
        self.telegraph_radius = 100

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True
        if (self.timer - self.telegraph) % self.interval == 0:
            dx = player.x - WIDTH // 2
            dy = player.y - HEIGHT // 2
            dist = math.hypot(dx, dy)
            if dist == 0:
                dist = 0.0001
            bullets.append(Bullet(WIDTH // 2, HEIGHT // 2, dx / dist, dy / dist, 4 + self.difficulty * 0.2))

class ScatterPopcorn(AttackPattern):
    def __init__(self, difficulty):
        super().__init__(difficulty, telegraph=55, duration=300 + difficulty * 10)
        self.allow_eating = False
        self.points = [
            {"x": random.randint(60, WIDTH - 60), "y": random.randint(60, HEIGHT - 60), "spawn_at": self.telegraph, "spawned": False}
            for _ in range(25)
        ]
        self.point_radius = 5
        self.spawn_interval = 15
        self.spawn_batch = 10
        self.max_spawns = 80
        self.subsequent_telegraph = 70

    def _spawn_ready_points(self, bullets):
        for point in self.points:
            if not point["spawned"] and point["spawn_at"] <= self.timer:
                b = Bullet(point["x"], point["y"], 0, 0, 0)
                b.radius = self.point_radius
                b.color = RED
                bullets.append(b)
                point["spawned"] = True

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True
        if self.timer == self.telegraph:
            self._spawn_ready_points(bullets)
        if (self.timer - self.telegraph) % self.spawn_interval == 0:
            active_count = len([point for point in self.points if point["spawned"]])
            if len(self.points) < self.max_spawns:
                for _ in range(self.spawn_batch):
                    if len(self.points) >= self.max_spawns:
                        break
                    self.points.append({
                        "x": random.randint(60, WIDTH - 60),
                        "y": random.randint(60, HEIGHT - 60),
                        "spawn_at": self.timer + self.subsequent_telegraph,
                        "spawned": False
                    })
        self._spawn_ready_points(bullets)

    def draw(self, win):
        for point in self.points:
            if not point["spawned"]:
                pygame.draw.circle(win, PINK, (point["x"], point["y"]), self.point_radius)
                pygame.draw.circle(win, RED, (point["x"], point["y"]), self.point_radius, 2)

class LaserSpin(AttackPattern):
    def __init__(self, difficulty):
        super().__init__(difficulty, telegraph=45, duration=240 + difficulty * 10)
        self.angle = 0
        self.spin_speed = 0.064
        self.beam_length = 450
        self.beam_width = 16
        self.telegraph_radius = 100

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True
        self.spin_speed = 0.0225
        if player is not None:
            if player.speed >= 7:
                self.spin_speed = 0.04
            elif player.speed >= 6:
                self.spin_speed = 0.0325
            elif player.speed >= 5:
                self.spin_speed = 0.0275
        self.angle += self.spin_speed

    def draw(self, win):
        if self.timer < self.telegraph:
            for i in range(4):
                angle = self.angle + i * math.pi / 2
                x2 = WIDTH // 2 + math.cos(angle) * self.beam_length
                y2 = HEIGHT // 2 + math.sin(angle) * self.beam_length
                x3 = WIDTH // 2 + math.cos(angle + 0.08) * self.beam_length
                y3 = HEIGHT // 2 + math.sin(angle + 0.08) * self.beam_length
                draw_translucent_polygon(win, [(WIDTH // 2, HEIGHT // 2), (x2, y2), (x3, y3)], (255, 180, 220, 70))
            pygame.draw.circle(win, PINK, (WIDTH // 2, HEIGHT // 2), 24, 3)
            return
        for i in range(4):
            angle = self.angle + i * math.pi / 2
            x2 = WIDTH // 2 + math.cos(angle) * self.beam_length
            y2 = HEIGHT // 2 + math.sin(angle) * self.beam_length
            pygame.draw.line(win, RED, (WIDTH // 2, HEIGHT // 2), (x2, y2), self.beam_width)

    def check_collision(self, player):
        if self.timer < self.telegraph:
            return False
        for i in range(4):
            angle = self.angle + i * math.pi / 2
            x2 = WIDTH // 2 + math.cos(angle) * self.beam_length
            y2 = HEIGHT // 2 + math.sin(angle) * self.beam_length
            if point_line_distance(player.x, player.y, WIDTH // 2, HEIGHT // 2, x2, y2) < player.radius + self.beam_width / 2:
                return True
        return False


class DuplicatingBullets(AttackPattern):
    def __init__(self, difficulty):
        super().__init__(difficulty, telegraph=60, duration=300 + difficulty * 10)
        self.allow_eating = False
        self.stage = 0
        self.stage_timer = 0
        self.stage_durations = [60, 60, 60]  # Time per stage
        self.bullets = []
        self._init_bullets()

    def _init_bullets(self):
        for _ in range(2):
            angle = random.uniform(0, 2 * math.pi)
            speed = 2
            radius = 12
            b = Bullet(WIDTH // 2 + math.cos(angle) * 50, HEIGHT // 2 + math.sin(angle) * 50, math.cos(angle), math.sin(angle), speed)
            b.radius = radius
            b.color = RED
            self.bullets.append(b)

    def _duplicate_bullets(self, new_radius, new_speed):
        new_bullets = []
        for b in self.bullets:
            for _ in range(2):
                angle_offset = random.uniform(-0.5, 0.5)
                new_angle = math.atan2(b.vy, b.vx) + angle_offset
                nb = Bullet(b.x, b.y, math.cos(new_angle), math.sin(new_angle), new_speed)
                nb.radius = new_radius
                nb.color = RED
                new_bullets.append(nb)
        self.bullets = new_bullets

    def update(self, bullets, player=None):
        self.timer += 1
        if self.timer < self.telegraph:
            return
        self.active = True
        self.stage_timer += 1
        if self.stage < len(self.stage_durations) and self.stage_timer >= self.stage_durations[self.stage]:
            self.stage += 1
            self.stage_timer = 0
            if self.stage == 1:
                self._duplicate_bullets(8, 3)
            elif self.stage == 2:
                self._duplicate_bullets(6, 3)
                self.allow_eating = True
        # Update bullets with bouncing
        for b in self.bullets:
            b.x += b.vx
            b.y += b.vy
            if b.x - b.radius < 0 or b.x + b.radius > WIDTH:
                b.vx = -b.vx
            if b.y - b.radius < 0 or b.y + b.radius > HEIGHT:
                b.vy = -b.vy
        # Add to global bullets if not already
        for b in self.bullets:
            if b not in bullets:
                bullets.append(b)

    def draw(self, win):
        if self.timer < self.telegraph:
            pygame.draw.circle(win, PINK, (WIDTH // 2, HEIGHT // 2), 30, 3)
        for b in self.bullets:
            b.draw(win)


def class_select():
    selecting = True
    while selecting:
        WIN.fill(BLACK)
        draw_text(WIN, "Choose Player Type:", 220, 150)
        draw_text(WIN, "1 - Healer", 240, 220)
        draw_text(WIN, "2 - Shield", 240, 260)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return "healer"
                if event.key == pygame.K_2:
                    return "shield"

def main():
    role = class_select()
    player = Player(role)

    bullets = []
    powerup = None
    powerup_timer = 0
    powerup_msg = None
    powerup_msg_timer = 0

    score = 0
    difficulty = 1

    patterns = [RadialBurst, SpiralStream, TargetShots, ScatterPopcorn, LaserSpin, DuplicatingBullets]
    current = random.choice(patterns)(difficulty)

    clock = pygame.time.Clock()

    running = True
    while running:
        clock.tick(60)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    player.activate(bullets, current)

        player.update(keys)

        if powerup is None:
            powerup_timer += 1
            if powerup_timer > 300:
                powerup = Powerup()
                powerup_timer = 0

        current.update(bullets, player)

        if current.finished():
            score += 1
            difficulty += 1
            bullets.clear()
            current = random.choice(patterns)(difficulty)

        for b in bullets[:]:
            b.update()
            if b.offscreen():
                bullets.remove(b)

        for b in bullets[:]:
            if player.shield > 0:
                if math.hypot(b.x - player.x, b.y - player.y) < player.radius + 30:
                    bullets.remove(b)
                    continue
            if math.hypot(b.x - player.x, b.y - player.y) < player.radius + b.radius:
                if player.invuln > 0:
                    bullets.remove(b)
                else:
                    player.lives -= 1
                    player.invuln = 60
                    bullets.remove(b)
                    if player.lives <= 0:
                        running = False

        if hasattr(current, 'handle_damage') and current.handle_damage(player):
            running = False
        elif hasattr(current, 'check_collision') and current.check_collision(player):
            if player.shield <= 0 and player.invuln == 0:
                player.lives -= 1
                player.invuln = 60
                if player.lives <= 0:
                    running = False

        if powerup and powerup.collide(player):
            display_names = {
                "speed": "Speed Boost",
                "slow": "Slow Bullets",
                "shield": "Shield",
                "heal": "Extra Life",
                "ghost": "Don't Take Damage from Bullets",
                "delay": "Delay Enemies"
            }
            powerup_msg = f"Power-up: {display_names.get(powerup.type, powerup.type.title())}"
            powerup_msg_timer = 180
            if powerup.type == "speed":
                player.speed = 6
            if powerup.type == "slow":
                for b in bullets:
                    b.vx *= 0.5
                    b.vy *= 0.5
            if powerup.type == "shield":
                player.shield = 180
            if powerup.type == "heal":
                player.lives = min(3, player.lives + 1)
            if powerup.type == "ghost":
                player.invuln = 180
            if powerup.type == "delay":
                current.timer = max(0, current.timer - 60)
            powerup = None

        WIN.fill(BLACK)
        current.draw(WIN)
        pygame.draw.circle(WIN, PINK, (WIDTH // 2, HEIGHT // 2), 20)
        pygame.draw.circle(WIN, WHITE, (WIDTH // 2, HEIGHT // 2), 10)
        player.draw(WIN)

        for b in bullets:
            b.draw(WIN)

        if powerup:
            powerup.draw(WIN)

        draw_text(WIN, f"Lives: {player.lives}", 10, 10)
        draw_text(WIN, f"Score: {score}", 10, 40)
        draw_text(WIN, f"Ability CD: {round(player.ability_cd / 60, 1)}s", 10, 70)
        if powerup_msg_timer > 0 and powerup_msg:
            img = FONT.render(powerup_msg, True, YELLOW)
            WIN.blit(img, (WIDTH//2 - img.get_width()//2, 100))
            powerup_msg_timer -= 1

        pygame.display.update()

    while True:
        WIN.fill(BLACK)
        draw_text(WIN, "Game Over", 240, 250)
        draw_text(WIN, f"Final Score: {score}", 230, 290)
        draw_text(WIN, "Press R to Restart", 210, 330)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                main()

if __name__ == "__main__":
    main()
