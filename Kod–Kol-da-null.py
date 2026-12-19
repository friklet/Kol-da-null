"""
Rogue of Isaac - Binding of Isaac style roguelike
Установка: pip install pygame
Управление: WASD/Стрелки - движение, Space/J - стрелять, 1/2/3 - выбрать апгрейд
"""
import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 900, 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rogue of Isaac")
clock = pygame.time.Clock()
FPS = 60

# ---- Layout ----
ROOM_LEFT = 60
ROOM_TOP = 90
ROOM_RIGHT = WIDTH - 60
ROOM_BOTTOM = HEIGHT - 40

# ---- Colors ----
BG = (18, 16, 24)
FLOOR = (44, 42, 58)
FLOOR_ALT = (38, 36, 52)
WALL = (76, 72, 96)
WALL_HI = (106, 102, 130)
WALL_DK = (52, 48, 72)
PLAYER_C = (100, 210, 255)
PLAYER_DK = (50, 130, 180)
ENEMY_C = (220, 70, 70)
ENEMY_DK = (150, 40, 40)
ENEMY2_C = (200, 60, 200)
ENEMY2_DK = (120, 30, 120)
ENEMY3_C = (230, 190, 70)
ENEMY3_DK = (160, 120, 30)
ENEMY4_C = (100, 180, 100)
ENEMY4_DK = (60, 110, 60)
BULLET_C = (255, 250, 140)
BULLET_E = (255, 110, 110)
HEART_C = (255, 60, 100)
COIN_C = (255, 215, 0)
TEXT_C = (240, 235, 245)
HUD_C = (26, 22, 36)
UPG_C = (100, 200, 150)

try:
    F_SMALL = pygame.font.SysFont("Arial", 16, bold=True)
    F_MED = pygame.font.SysFont("Arial", 22, bold=True)
    F_BIG = pygame.font.SysFont("Arial", 40, bold=True)
except Exception:
    F_SMALL = pygame.font.Font(None, 20)
    F_MED = pygame.font.Font(None, 26)
    F_BIG = pygame.font.Font(None, 44)


# =====================================================================
class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.radius = 16
        self.hp = 6
        self.max_hp = 6
        self.speed = 4.5
        self.damage = 1
        self.fire_rate = 18
        self.shoot_timer = 0
        self.dir_x, self.dir_y = 1, 0
        self.invuln = 0
        self.pierce = 0
        self.multishot = 1
        self.bullet_speed = 9

    def update(self, keys):
        dx = dy = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1

        if dx or dy:
            L = math.hypot(dx, dy)
            dx, dy = dx / L, dy / L
            self.dir_x, self.dir_y = dx, dy

        self.x += dx * self.speed
        self.y += dy * self.speed

        self.x = max(ROOM_LEFT + self.radius, min(ROOM_RIGHT - self.radius, self.x))
        self.y = max(ROOM_TOP + self.radius, min(ROOM_BOTTOM - self.radius, self.y))

        if self.shoot_timer > 0: self.shoot_timer -= 1
        if self.invuln > 0: self.invuln -= 1

    def try_shoot(self):
        if self.shoot_timer > 0:
            return []
        self.shoot_timer = self.fire_rate
        out = []
        base = math.atan2(self.dir_y, self.dir_x)
        for i in range(self.multishot):
            off = 0
            if self.multishot > 1:
                off = (i - (self.multishot - 1) / 2) * 0.2
            a = base + off
            bx = self.x + math.cos(a) * self.radius
            by = self.y + math.sin(a) * self.radius
            out.append(Bullet(bx, by,
                              math.cos(a) * self.bullet_speed,
                              math.sin(a) * self.bullet_speed,
                              self.damage, self.pierce, "player"))
        return out

    def take_damage(self, dmg=1):
        if self.invuln <= 0:
            self.hp -= dmg
            self.invuln = 60
            return True
        return False

    def draw(self, surf):
        # shadow
        pygame.draw.circle(surf, (20, 18, 26), (int(self.x), int(self.y) + 5), self.radius)
        col = PLAYER_C
        if self.invuln > 0 and self.invuln % 8 < 4:
            col = (255, 255, 255)
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, PLAYER_DK, (int(self.x), int(self.y)), self.radius, 3)
        # eyes
        ex, ey = self.dir_x * 6, self.dir_y * 6
        for sx in (-5, 5):
            pygame.draw.circle(surf, (255, 255, 255),
                               (int(self.x + ex + sx), int(self.y + ey - 2)), 4)
            pygame.draw.circle(surf, (20, 20, 30),
                               (int(self.x + ex + sx + self.dir_x * 2),
                                int(self.y + ey - 2 + self.dir_y * 2)), 2)


# =====================================================================
class Enemy:
    def __init__(self, x, y, kind="chaser"):
        self.x, self.y = x, y
        self.kind = kind
        self.alive = True
        self.hit_flash = 0

        if kind == "chaser":
            self.radius, self.speed = 18, 1.8
            self.hp = self.max_hp = 3
            self.color, self.dark = ENEMY_C, ENEMY_DK
        elif kind == "fast":
            self.radius, self.speed = 13, 3.2
            self.hp = self.max_hp = 2
            self.color, self.dark = ENEMY3_C, ENEMY3_DK
        elif kind == "tank":
            self.radius, self.speed = 26, 1.0
            self.hp = self.max_hp = 6
            self.color, self.dark = ENEMY2_C, ENEMY2_DK
        else:  # shooter
            self.radius, self.speed = 16, 1.4
            self.hp = self.max_hp = 3
            self.color, self.dark = ENEMY4_C, ENEMY4_DK
            self.shoot_timer = random.randint(60, 120)

    def update(self, player, bullets):
        if not self.alive:
            return
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy) or 1

        if self.kind == "shooter":
            if dist > 200:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
            elif dist < 150:
                self.x -= (dx / dist) * self.speed * 0.5
                self.y -= (dy / dist) * self.speed * 0.5
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                self.shoot_timer = 90
                bs = 5
                bullets.append(Bullet(self.x, self.y,
                                      (dx / dist) * bs, (dy / dist) * bs,
                                      1, 0, "enemy"))
        else:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

        self.x = max(ROOM_LEFT + self.radius, min(ROOM_RIGHT - self.radius, self.x))
        self.y = max(ROOM_TOP + self.radius, min(ROOM_BOTTOM - self.radius, self.y))

        if self.hit_flash > 0:
            self.hit_flash -= 1

    def take_damage(self, dmg):
        self.hp -= dmg
        self.hit_flash = 8
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def draw(self, surf):
        if not self.alive:
            return
        pygame.draw.ellipse(surf, (20, 18, 26),
                            (self.x - self.radius, self.y + self.radius * 0.6,
                             self.radius * 2, self.radius * 0.8))
        col = (255, 255, 255) if self.hit_flash > 0 else self.color
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, self.dark, (int(self.x), int(self.y)), self.radius, 3)
        # eyes
        er = max(2, self.radius // 5)
        pygame.draw.circle(surf, (255, 255, 255),
                           (int(self.x - self.radius * 0.3), int(self.y - 3)), er)
        pygame.draw.circle(surf, (255, 255, 255),
                           (int(self.x + self.radius * 0.3), int(self.y - 3)), er)
        pygame.draw.circle(surf, (20, 20, 30),
                           (int(self.x - self.radius * 0.3), int(self.y - 2)), max(1, er - 1))
        pygame.draw.circle(surf, (20, 20, 30),
                           (int(self.x + self.radius * 0.3), int(self.y - 2)), max(1, er - 1))
        # hp bar
        if self.hp < self.max_hp:
            bw = self.radius * 2
            bh = 4
            bx = self.x - self.radius
            by = self.y - self.radius - 10
            pygame.draw.rect(surf, (60, 20, 20), (bx, by, bw, bh))
            pygame.draw.rect(surf, (220, 60, 60),
                             (bx, by, bw * self.hp / self.max_hp, bh))


# =====================================================================
class Bullet:
    def __init__(self, x, y, vx, vy, damage, pierce=0, owner="player"):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.damage = damage
        self.pierce = pierce
        self.owner = owner
        self.radius = 6
        self.alive = True
        self.life = 180
        self.hit = set()

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.alive = False
        if (self.x < ROOM_LEFT or self.x > ROOM_RIGHT
                or self.y < ROOM_TOP or self.y > ROOM_BOTTOM):
            self.alive = False

    def draw(self, surf):
        col = BULLET_C if self.owner == "player" else BULLET_E
        pygame.draw.circle(surf, col, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, (255, 255, 255),
                           (int(self.x), int(self.y)), max(1, self.radius - 3))


# =====================================================================
class Pickup:
    def __init__(self, x, y, kind):
        self.x, self.y = x, y
        self.kind = kind
        self.alive = True
        self.radius = 12
        self.bob = random.uniform(0, math.pi * 2)

    def update(self):
        self.bob += 0.1

    def draw(self, surf):
        yoff = math.sin(self.bob) * 3
        if self.kind == "heart":
            x, y = self.x, self.y + yoff
            r = 7
            pygame.draw.circle(surf, HEART_C, (int(x - 5), int(y - 3)), r)
            pygame.draw.circle(surf, HEART_C, (int(x + 5), int(y - 3)), r)
            pygame.draw.polygon(surf, HEART_C,
                                [(x - 12, y), (x + 12, y), (x, y + 12)])
            pygame.draw.circle(surf, (255, 255, 255), (int(x - 3), int(y - 3)), 2)
        else:
            y = self.y + yoff
            pygame.draw.circle(surf, COIN_C, (int(self.x), int(y)), self.radius)
            pygame.draw.circle(surf, (200, 160, 0),
                               (int(self.x), int(y)), self.radius, 2)
            pygame.draw.circle(surf, (255, 240, 150),
                               (int(self.x - 3), int(y - 3)), 3)


# =====================================================================
def generate_wave(wave_num, px, py):
    enemies = []
    kinds = []
    if wave_num >= 1:
        kinds += ["chaser"] * min(2 + wave_num // 2, 5)
    if wave_num >= 3:
        kinds += ["fast"] * min(wave_num // 3, 2)
    if wave_num >= 3:
        kinds += ["shooter"] * min(1 + (wave_num - 3) // 4, 2)
    if wave_num >= 5:
        kinds += ["tank"] * min((wave_num - 5) // 3 + 1, 2)

    for kind in kinds:
        for _ in range(30):
            angle = random.uniform(0, math.pi * 2)
            dist = random.uniform(180, 340)
            ex = px + math.cos(angle) * dist
            ey = py + math.sin(angle) * dist
            ex = max(ROOM_LEFT + 40, min(ROOM_RIGHT - 40, ex))
            ey = max(ROOM_TOP + 40, min(ROOM_BOTTOM - 40, ey))
            if math.hypot(ex - px, ey - py) > 150:
                enemies.append(Enemy(ex, ey, kind))
                break
    return enemies


UPGRADES = [
    ("Damage Up",       "Bullets deal +1 damage",
     lambda p: setattr(p, 'damage', p.damage + 1)),
    ("Speed Up",        "Move 0.8 units faster",
     lambda p: setattr(p, 'speed', p.speed + 0.8)),
    ("Fire Rate Up",    "Shoot 4 frames faster",
     lambda p: setattr(p, 'fire_rate', max(4, p.fire_rate - 4))),
    ("Max HP Up",       "Gain +2 max health",
     lambda p: (setattr(p, 'max_hp', p.max_hp + 2),
                setattr(p, 'hp', p.hp + 2))),
    ("Piercing Shots",  "Bullets pierce +1 enemy",
     lambda p: setattr(p, 'pierce', p.pierce + 1)),
    ("Multi Shot",      "Fire +1 extra bullet",
     lambda p: setattr(p, 'multishot', p.multishot + 1)),
    ("Faster Bullets",  "Bullets fly faster",
     lambda p: setattr(p, 'bullet_speed', p.bullet_speed + 2)),
    ("Big Bullets",     "Bullets deal +1 damage, slower fire",
     lambda p: (setattr(p, 'damage', p.damage + 1),
                setattr(p, 'fire_rate', p.fire_rate + 3))),
    ("Vampire",         "Heal +3 HP now",
     lambda p: setattr(p, 'hp', min(p.max_hp, p.hp + 3))),
]


# =====================================================================
def draw_room(surf):
    # wall base
    pygame.draw.rect(surf, WALL, (0, 60, WIDTH, HEIGHT - 60))
    # floor
    pygame.draw.rect(surf, FLOOR,
                     (ROOM_LEFT, ROOM_TOP,
                      ROOM_RIGHT - ROOM_LEFT, ROOM_BOTTOM - ROOM_TOP))
    # checkerboard tiles
    tile = 40
    for gx in range(0, ROOM_RIGHT - ROOM_LEFT, tile):
        for gy in range(0, ROOM_BOTTOM - ROOM_TOP, tile):
            if (gx // tile + gy // tile) % 2 == 0:
                pygame.draw.rect(surf, FLOOR_ALT,
                                 (ROOM_LEFT + gx, ROOM_TOP + gy, tile, tile))
    # bevels
    pygame.draw.rect(surf, WALL_HI,
                     (ROOM_LEFT - 4, ROOM_TOP - 4, ROOM_RIGHT - ROOM_LEFT + 8, 4))
    pygame.draw.rect(surf, WALL_HI,
                     (ROOM_LEFT - 4, ROOM_TOP - 4, 4, ROOM_BOTTOM - ROOM_TOP + 8))
    pygame.draw.rect(surf, WALL_DK,
                     (ROOM_LEFT - 4, ROOM_BOTTOM, ROOM_RIGHT - ROOM_LEFT + 8, 4))
    pygame.draw.rect(surf, WALL_DK,
                     (ROOM_RIGHT, ROOM_TOP - 4, 4, ROOM_BOTTOM - ROOM_TOP + 8))


def draw_hud(surf, player, wave, coins):
    pygame.draw.rect(surf, HUD_C, (0, 0, WIDTH, 60))
    pygame.draw.line(surf, WALL_HI, (0, 60), (WIDTH, 60), 2)

    # HP hearts
    spacing = 22 if player.max_hp <= 10 else 18
    r = 6 if player.max_hp <= 10 else 5
    for i in range(player.max_hp):
        hx = 20 + i * spacing
        hy = 30
        full = i < player.hp
        col = HEART_C if full else (60, 40, 50)
        pygame.draw.circle(surf, col, (int(hx - 3.5), int(hy - 2.5)), r)
        pygame.draw.circle(surf, col, (int(hx + 3.5), int(hy - 2.5)), r)
        pygame.draw.polygon(surf, col,
                            [(hx - 9, hy), (hx + 9, hy), (hx, hy + 9)])

    # wave
    wtxt = F_MED.render(f"WAVE {wave}/10", True, TEXT_C)
    surf.blit(wtxt, (WIDTH // 2 - wtxt.get_width() // 2, 15))

    # coins
    ctxt = F_MED.render(f"{coins} COINS", True, COIN_C)
    surf.blit(ctxt, (WIDTH - ctxt.get_width() - 20, 15))


def draw_upgrade_screen(surf, choices):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    surf.blit(overlay, (0, 0))

    title = F_BIG.render("CHOOSE AN UPGRADE", True, TEXT_C)
    surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 90))

    card_w, card_h = 240, 310
    gap = 30
    total_w = 3 * card_w + 2 * gap
    start_x = (WIDTH - total_w) // 2

    for i, (name, desc, _) in enumerate(choices):
        x = start_x + i * (card_w + gap)
        y = 200
        pygame.draw.rect(surf, (50, 46, 68),
                         (x, y, card_w, card_h), border_radius=12)
        pygame.draw.rect(surf, UPG_C,
                         (x, y, card_w, card_h), 3, border_radius=12)

        num = F_BIG.render(str(i + 1), True, UPG_C)
        surf.blit(num, (x + card_w // 2 - num.get_width() // 2, y + 20))

        ntxt = F_MED.render(name, True, TEXT_C)
        surf.blit(ntxt, (x + card_w // 2 - ntxt.get_width() // 2, y + 95))

        # wrap description
        words = desc.split()
        line, lines = "", []
        for w in words:
            test = (line + " " + w) if line else w
            if F_SMALL.size(test)[0] > card_w - 30:
                lines.append(line)
                line = w
            else:
                line = test
        if line:
            lines.append(line)
        for j, ln in enumerate(lines):
            dtxt = F_SMALL.render(ln, True, (200, 195, 220))
            surf.blit(dtxt, (x + card_w // 2 - dtxt.get_width() // 2,
                             y + 155 + j * 22))

    hint = F_MED.render("Press 1, 2, or 3", True, TEXT_C)
    surf.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 80))


def draw_gameover(surf, wave, coins):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 200))
    surf.blit(overlay, (0, 0))
    title = F_BIG.render("GAME OVER", True, (255, 80, 80))
    surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 180))
    info = F_MED.render(f"Reached wave {wave}  -  {coins} coins",
                        True, TEXT_C)
    surf.blit(info, (WIDTH // 2 - info.get_width() // 2, 280))
    restart = F_MED.render("Press R to restart", True, UPG_C)
    surf.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 340))


def draw_victory(surf, coins):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surf.blit(overlay, (0, 0))
    title = F_BIG.render("VICTORY!", True, UPG_C)
    surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 180))
    info = F_MED.render(f"You survived 10 waves!  {coins} coins",
                        True, TEXT_C)
    surf.blit(info, (WIDTH // 2 - info.get_width() // 2, 280))
    restart = F_MED.render("Press R to play again", True, UPG_C)
    surf.blit(restart, (WIDTH // 2 - restart.get_width() // 2, 340))


# =====================================================================
def main():
    player = Player((ROOM_LEFT + ROOM_RIGHT) / 2, (ROOM_TOP + ROOM_BOTTOM) / 2)
    enemies, bullets, pickups = [], [], []
    coins = 0
    wave = 0
    state = "playing"
    upgrade_choices = []
    wave_transition = 0
    flash_red = 0

    def start_wave():
        nonlocal wave, enemies, wave_transition
        wave += 1
        enemies = generate_wave(wave, player.x, player.y)
        wave_transition = 60

    start_wave()

    running = True
    while running:
        clock.tick(FPS)

        # ----- events -----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if state == "upgrade":
                    idx = -1
                    if event.key in (pygame.K_1, pygame.K_KP1): idx = 0
                    elif event.key in (pygame.K_2, pygame.K_KP2): idx = 1
                    elif event.key in (pygame.K_3, pygame.K_KP3): idx = 2
                    if 0 <= idx < len(upgrade_choices):
                        upgrade_choices[idx][2](player)
                        state = "playing"
                        start_wave()

                elif state in ("gameover", "victory") and event.key == pygame.K_r:
                    player = Player((ROOM_LEFT + ROOM_RIGHT) / 2,
                                    (ROOM_TOP + ROOM_BOTTOM) / 2)
                    enemies, bullets, pickups = [], [], []
                    coins = 0
                    wave = 0
                    state = "playing"
                    flash_red = 0
                    start_wave()

        # ----- update -----
        if state == "playing":
            keys = pygame.key.get_pressed()
            player.update(keys)

            if keys[pygame.K_SPACE] or keys[pygame.K_j]:
                bullets.extend(player.try_shoot())

            if wave_transition > 0:
                wave_transition -= 1

            # enemies
            for e in enemies:
                e.update(player, bullets)
                if e.alive:
                    if math.hypot(e.x - player.x, e.y - player.y) < e.radius + player.radius:
                        if player.take_damage(1):
                            flash_red = 10

            # bullets
            for b in bullets:
                b.update()
                if b.owner == "player":
                    for e in enemies:
                        if e.alive and id(e) not in b.hit:
                            if math.hypot(b.x - e.x, b.y - e.y) < e.radius + b.radius:
                                if e.take_damage(b.damage):
                                    r = random.random()
                                    if r < 0.15:
                                        pickups.append(Pickup(e.x, e.y, "heart"))
                                    elif r < 0.50:
                                        pickups.append(Pickup(e.x, e.y, "coin"))
                                b.hit.add(id(e))
                                if b.pierce > 0:
                                    b.pierce -= 1
                                else:
                                    b.alive = False
                                    break
                else:
                    if math.hypot(b.x - player.x, b.y - player.y) < player.radius + b.radius:
                        if player.take_damage(1):
                            flash_red = 10
                        b.alive = False

            # pickups
            for p in pickups:
                p.update()
                if math.hypot(p.x - player.x, p.y - player.y) < p.radius + player.radius:
                    if p.kind == "heart":
                        if player.hp < player.max_hp:
                            player.hp = min(player.max_hp, player.hp + 2)
                            p.alive = False
                    elif p.kind == "coin":
                        coins += 1
                        p.alive = False

            # cleanup
            enemies = [e for e in enemies if e.alive]
            bullets = [b for b in bullets if b.alive]
            pickups = [p for p in pickups if p.alive]

            # state checks
            if player.hp <= 0:
                state = "gameover"
            elif not enemies:
                if wave >= 10:
                    state = "victory"
                else:
                    upgrade_choices = random.sample(UPGRADES, 3)
                    state = "upgrade"

        # ----- draw -----
        screen.fill(BG)
        draw_room(screen)

        for p in pickups:
            p.draw(screen)
        for e in enemies:
            e.draw(screen)
        for b in bullets:
            b.draw(screen)
        player.draw(screen)

        draw_hud(screen, player, wave, coins)

        if wave_transition > 0 and state == "playing":
            t = F_BIG.render(f"WAVE {wave}", True, TEXT_C)
            screen.blit(t, (WIDTH // 2 - t.get_width() // 2,
                            HEIGHT // 2 - t.get_height() // 2))

        if flash_red > 0:
            flash_red -= 1
            ov = pygame.Surface((WIDTH, HEIGHT))
            ov.set_alpha(int(flash_red * 8))
            ov.fill((255, 0, 0))
            screen.blit(ov, (0, 0))

        if state == "upgrade":
            draw_upgrade_screen(screen, upgrade_choices)
        elif state == "gameover":
            draw_gameover(screen, wave, coins)
        elif state == "victory":
            draw_victory(screen, coins)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()