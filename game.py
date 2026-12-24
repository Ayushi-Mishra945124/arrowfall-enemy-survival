import os
import pygame
import random
import math

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
ASSET_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REFERENCE_W, REFERENCE_H = 800, 600
VIEW_SCALE = min(WIDTH / REFERENCE_W, HEIGHT / REFERENCE_H)
clock = pygame.time.Clock()
PIXEL_FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "PressStart2P-Regular.ttf")
HUD_FONT_PX = max(16, min(46, int(round(21 * VIEW_SCALE))))
MENU_FONT_PX = max(20, min(56, int(round(28 * VIEW_SCALE))))


def make_pixel_font(px):
    if os.path.isfile(PIXEL_FONT_PATH):
        return pygame.font.Font(PIXEL_FONT_PATH, px)
    return pygame.font.SysFont("courier new", px)


font_hud = make_pixel_font(HUD_FONT_PX)
font_menu = make_pixel_font(MENU_FONT_PX)

# Dark green / black UI theme
THEME_SHADOW = (2, 5, 4)
THEME_HUD = (168, 218, 172)
THEME_HEALTH_NUM = (236, 255, 238)
THEME_OUTLINE_HUD = (6, 12, 9)
THEME_BAR_BG_OUT = (10, 20, 15)
THEME_BAR_BG_IN = (22, 36, 28)
THEME_BAR_FILL_HI = (90, 226, 140)
THEME_BAR_FILL_WARN = (220, 180, 92)
THEME_BAR_FILL_LOW = (220, 95, 88)
THEME_BTN_BEZEL_LT = (70, 120, 82)
THEME_BTN_BEZEL_DK = (8, 16, 12)
THEME_DANGER = (200, 90, 92)
THEME_OUTLINE_DANGER = (76, 26, 26)
THEME_OVERLAY = (3, 14, 10, 182)
THEME_BTN_FACE = (16, 28, 22)
THEME_BTN_FACE_HI = (24, 44, 34)
THEME_BTN_FACE_DIS = (12, 20, 17)
THEME_BTN_BORDER = (44, 105, 68)
THEME_BTN_BORDER_DIS = (36, 52, 42)
THEME_BTN_TEXT = (196, 238, 202)
THEME_BTN_TEXT_DIS = (88, 110, 94)
THEME_AIM = (150, 226, 164)
THEME_SHIELD_RING = (72, 178, 138)

PLAYER_SIZE = max(52, int(round(64 * VIEW_SCALE)))
BOW_SPRITE_SIZE = max(58, int(round(76 * VIEW_SCALE)))
BULLET_SPRITE_SCALE_NORMAL = max(3, int(round(4 * VIEW_SCALE)))
BULLET_SPRITE_SCALE_HEAVY = max(4, int(round(5 * VIEW_SCALE)))
POWERUP_SIZE = max(18, int(round(26 * VIEW_SCALE)))
SPAWN_EDGE_PAD = max(24, int(round(40 * VIEW_SCALE)))
ZOMBIE_R_GREEN = max(13, int(round(16 * VIEW_SCALE)))
ZOMBIE_R_RED = max(17, int(round(22 * VIEW_SCALE)))
ZOMBIE_CONTACT_DIST = max(16, int(round(20 * VIEW_SCALE)))
ZOMBIE_PUSH_DISTANCE = max(18, int(round(24 * VIEW_SCALE)))
AIM_ASSIST_RADIUS = max(110, int(round(150 * VIEW_SCALE)))
BULLET_SPEED = 10.0 * VIEW_SCALE
AIM_LINE_LENGTH = max(160, int(round(220 * VIEW_SCALE)))
AIM_LINE_STEP = max(10, int(round(14 * VIEW_SCALE)))
AIM_DOT_RADIUS = max(2, int(round(3 * VIEW_SCALE)))
CROSSHAIR_RING = max(6, int(round(8 * VIEW_SCALE)))
CROSSHAIR_HALF = max(10, int(round(12 * VIEW_SCALE)))
SHIELD_RING_PAD = max(6, int(round(8 * VIEW_SCALE)))
SHIELD_POWERUP_PULSE_PX = max(4, int(round(6 * VIEW_SCALE)))
player_speed = max(4, int(round(5 * VIEW_SCALE)))
BUTTON_WIDTH = max(280, int(round(300 * VIEW_SCALE)))
BUTTON_HEIGHT = max(62, int(round(70 * VIEW_SCALE)))
BTN_STACK_GAP = max(16, int(round(18 * VIEW_SCALE)))
HUD_BAR_MAX_WIDTH = max(140, min(int(WIDTH * 0.32), int(round(288 * VIEW_SCALE))))
HUD_BAR_HEIGHT = max(10, int(round(14 * VIEW_SCALE)))
HUD_BAR_BORDER = max(3, int(round(3 * VIEW_SCALE)))

FRAME_SIZE = 24
ANIMATION_SPEED = 0.22
BOW_FRONT_OFFSET_DEG = 90  # Adjust so bow tip matches projectile direction.

# Player + bow sprites
player_sheet = pygame.image.load('Player/Girl-Sheet.png').convert_alpha()
frame_count = player_sheet.get_width() // FRAME_SIZE
player_frames = []
for i in range(frame_count):
    frame = player_sheet.subsurface((i * FRAME_SIZE, 0, FRAME_SIZE, FRAME_SIZE))
    # Keep pixel-art look crisp: nearest-neighbor style scaling only.
    frame_upscaled = pygame.transform.scale2x(frame)
    player_frames.append(pygame.transform.scale(frame_upscaled, (PLAYER_SIZE, PLAYER_SIZE)))
fallen_player_frame = player_frames[-1]

# Directional frame ranges from the full sheet (44 total frames).
# Tune these ranges if your sheet uses a different order.
FACING_RANGES = {
    "down": (0, 10),    # front body (S)
    "left": (11, 21),   # side body (A)
    "right": (22, 32),  # side body (D)
    "up": (33, 43),     # back body (W)
}
bow_sheet = pygame.image.load('Player/Bow.png').convert_alpha()
bow_frame = bow_sheet.subsurface((0, 0, 48, 48))
bow_upscaled = pygame.transform.scale2x(bow_frame)
bow_sprite_base = pygame.transform.scale(bow_upscaled, (BOW_SPRITE_SIZE, BOW_SPRITE_SIZE))
bow_sprite_base.fill((215, 215, 215, 255), special_flags=pygame.BLEND_RGBA_MULT)

# Bullet sprites (Player/Arrow.png faces up; rotate to travel direction)
bullet_sheet = pygame.image.load('Player/Arrow.png').convert_alpha()
_bw, _bh = bullet_sheet.get_size()
bullet_sprite_normal = pygame.transform.scale(
    bullet_sheet, (_bw * BULLET_SPRITE_SCALE_NORMAL, _bh * BULLET_SPRITE_SCALE_NORMAL)
)
_bhw, _bhh = _bw * BULLET_SPRITE_SCALE_HEAVY, _bh * BULLET_SPRITE_SCALE_HEAVY
bullet_sprite_heavy = pygame.transform.scale(bullet_sheet, (_bhw, _bhh)).copy()
bullet_sprite_heavy.fill((255, 170, 95, 255), special_flags=pygame.BLEND_RGBA_MULT)
# Match bow: screen y-down, sprite “up” aligns with +90° offset from atan2 velocity.
BULLET_ANGLE_OFFSET_DEG = BOW_FRONT_OFFSET_DEG


def bullet_hit_radius_for_heavy(heavy):
    sw, sh = (bullet_sprite_heavy if heavy else bullet_sprite_normal).get_size()
    return 0.48 * math.sqrt(sw * sw + sh * sh)


def draw_rotated_bullet(surf, x, y, vx, vy, heavy):
    sprite = bullet_sprite_heavy if heavy else bullet_sprite_normal
    ang = -math.degrees(math.atan2(vy, vx)) + BULLET_ANGLE_OFFSET_DEG
    rot = pygame.transform.rotozoom(sprite, ang, 1.0)
    r = rot.get_rect(center=(int(x), int(y)))
    surf.blit(rot, r)


# Load background layers
background_layers = []
for i in range(1, 7):
    img = pygame.image.load(f'PNG/Hills Layer 0{i}.png').convert_alpha()
    img = pygame.transform.scale(img, (WIDTH, HEIGHT))
    background_layers.append(img)

player_pos = [WIDTH // 2 - PLAYER_SIZE // 2, HEIGHT // 2 - PLAYER_SIZE // 2]
player_health = 100
score = 0

zombies = []
bullets = []
# Orange power-up: each heavy shot applies this much damage (= 3 normal bullets).
HEAVY_BULLET_DAMAGE = 3
MAX_POWERUPS = 3

POWERUP_KINDS = ("health", "heavy", "shield", "freeze")
_powerup_deck = []


def _ensure_powerup_deck():
    global _powerup_deck
    if not _powerup_deck:
        _powerup_deck = list(POWERUP_KINDS)
        random.shuffle(_powerup_deck)


def next_fair_powerup_type():
    global _powerup_deck
    _ensure_powerup_deck()
    return _powerup_deck.pop()


POWERUP_COLORS = {
    "health": (178, 72, 82),
    "heavy": (210, 148, 72),
    "shield": (130, 118, 178),
    "freeze": (110, 178, 158),
}

def load_optional_scaled_sprite(filename, size):
    path = os.path.join(ASSET_BASE_DIR, filename)
    if not os.path.isfile(path):
        return None
    try:
        return pygame.transform.scale(pygame.image.load(path).convert_alpha(), size)
    except (pygame.error, FileNotFoundError):
        return None


def draw_animated_shield_powerup(surface, sprite, target_rect, now_ms):
    cx, cy = target_rect.center
    pulse = 0.5 + 0.5 * math.sin(now_ms * 0.01)
    scale = 1.0 + 0.16 * pulse
    anim_w = max(8, int(round(target_rect.width * scale)))
    anim_h = max(8, int(round(target_rect.height * scale)))
    anim_sprite = pygame.transform.scale(sprite, (anim_w, anim_h))
    anim_rect = anim_sprite.get_rect(center=(cx, cy))

    ring_radius = max(anim_w, anim_h) // 2 + int(round(SHIELD_POWERUP_PULSE_PX * pulse))
    ring_color = (120, 226, 188, 160)
    ring_surf = pygame.Surface((ring_radius * 2 + 6, ring_radius * 2 + 6), pygame.SRCALPHA)
    pygame.draw.circle(ring_surf, ring_color, (ring_radius + 3, ring_radius + 3), ring_radius, 2)
    ring_rect = ring_surf.get_rect(center=(cx, cy))
    surface.blit(ring_surf, ring_rect)
    surface.blit(anim_sprite, anim_rect)


shield_powerup_sprite = (
    load_optional_scaled_sprite("energyshield.gif", (POWERUP_SIZE, POWERUP_SIZE))
    or load_optional_scaled_sprite("eneryshied.gif", (POWERUP_SIZE, POWERUP_SIZE))
)
green_enemy_sprite = load_optional_scaled_sprite("green_enemy.gif", (ZOMBIE_R_GREEN * 2, ZOMBIE_R_GREEN * 2))
red_enemy_sprite = load_optional_scaled_sprite("red_enemy.gif", (ZOMBIE_R_RED * 2, ZOMBIE_R_RED * 2))

powerups = []
active_powerups = {"heavy": 0, "shield": 0, "freeze": 0}
next_powerup_spawn_at = pygame.time.get_ticks() + random.randint(5500, 9500)

menu_top = int(round(HEIGHT * 0.30))
_menu_resume_y = menu_top
_menu_restart_y = _menu_resume_y + BUTTON_HEIGHT + BTN_STACK_GAP
_menu_exit_y = _menu_restart_y + BUTTON_HEIGHT + BTN_STACK_GAP
resume_button = pygame.Rect(WIDTH // 2 - BUTTON_WIDTH // 2, _menu_resume_y, BUTTON_WIDTH, BUTTON_HEIGHT)
restart_button = pygame.Rect(WIDTH // 2 - BUTTON_WIDTH // 2, _menu_restart_y, BUTTON_WIDTH, BUTTON_HEIGHT)
exit_button = pygame.Rect(WIDTH // 2 - BUTTON_WIDTH // 2, _menu_exit_y, BUTTON_WIDTH, BUTTON_HEIGHT)
MENU_SUB_CENTER_Y = _menu_resume_y - max(24, int(round(32 * VIEW_SCALE)))
MENU_TITLE_CENTER_Y = MENU_SUB_CENTER_Y - max(34, int(round(44 * VIEW_SCALE)))
GAME_OVER_POP_MS = 1200
GAME_OVER_GAP_MS = 260

def reset_game():
    global _powerup_deck, game_over_started_at
    player_pos[0] = WIDTH // 2 - PLAYER_SIZE // 2
    player_pos[1] = HEIGHT // 2 - PLAYER_SIZE // 2
    zombies.clear()
    bullets.clear()
    powerups.clear()
    _powerup_deck.clear()
    active_powerups["heavy"] = 0
    active_powerups["shield"] = 0
    active_powerups["freeze"] = 0
    game_over_started_at = None
    return 100, 0, False

def spawn_powerup():
    if len(powerups) >= MAX_POWERUPS:
        return
    power_type = next_fair_powerup_type()
    x = random.randint(SPAWN_EDGE_PAD, WIDTH - SPAWN_EDGE_PAD)
    y = random.randint(SPAWN_EDGE_PAD, HEIGHT - SPAWN_EDGE_PAD)
    rect = pygame.Rect(x - POWERUP_SIZE // 2, y - POWERUP_SIZE // 2, POWERUP_SIZE, POWERUP_SIZE)
    powerups.append({"type": power_type, "rect": rect})

def apply_powerup(power_type):
    global player_health
    now = pygame.time.get_ticks()
    if power_type == "health":
        player_health = min(100, player_health + 10)
    elif power_type in active_powerups:
        active_powerups[power_type] = now + 6000

def get_aim_target(mouse_pos):
    # Keep visual aim and shot logic aligned.
    target_pos = mouse_pos
    if zombies:
        nearest_zombie = min(zombies, key=lambda z: (z[0]-mouse_pos[0])**2 + (z[1]-mouse_pos[1])**2)
        dist_to_zombie = math.sqrt((nearest_zombie[0]-mouse_pos[0])**2 + (nearest_zombie[1]-mouse_pos[1])**2)
        if dist_to_zombie < AIM_ASSIST_RADIUS:
            target_pos = (nearest_zombie[0], nearest_zombie[1])
    return target_pos

def spawn_zombie():
    x = random.choice([0, WIDTH])
    y = random.randint(0, HEIGHT)
    # Zombie variants: green (normal), red (tankier, slower, bigger).
    if random.random() < 0.22:
        zombies.append([x, y, "red", 3, ZOMBIE_R_RED, 0.65, (255, 70, 70)])
    else:
        zombies.append([x, y, "green", 1, ZOMBIE_R_GREEN, 1.0, (0, 255, 0)])

def shoot(mouse_pos):
    target_pos = get_aim_target(mouse_pos)
    start_x = player_pos[0] + PLAYER_SIZE // 2
    start_y = player_pos[1] + PLAYER_SIZE // 2
    dx = target_pos[0] - start_x
    dy = target_pos[1] - start_y
    dist = math.sqrt(dx**2 + dy**2)

    if dist == 0:
        return

    dx /= dist
    dy /= dist

    t = pygame.time.get_ticks()
    dmg = HEAVY_BULLET_DAMAGE if t < active_powerups["heavy"] else 1
    bullets.append([start_x, start_y, dx, dy, dmg])


def render_pixel_text(text, color, font_face=None):
    """Pixel/bitmap look: no font smoothing."""
    fnt = font_face or font_hud
    return fnt.render(str(text), False, color)


def blit_outline_pixel_text(surface, text, pos, color, font_face=None, outline_rgb=THEME_OUTLINE_HUD):
    """8-way 1px outline for chunky pixel-art HUD text."""
    x, y = int(pos[0]), int(pos[1])
    fnt = font_face or font_hud
    offs = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1))
    for ox, oy in offs:
        surface.blit(fnt.render(str(text), False, outline_rgb), (x + ox, y + oy))
    surface.blit(fnt.render(str(text), False, color), (x, y))


def blit_outline_centered(surface, text, center_xy, color, font_face=None, outline_rgb=THEME_OUTLINE_HUD):
    fnt = font_face or font_menu
    fg = fnt.render(str(text), False, color)
    r = fg.get_rect(center=center_xy)
    x, y = r.topleft
    offs = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1))
    for ox, oy in offs:
        surface.blit(fnt.render(str(text), False, outline_rgb), (x + ox, y + oy))
    surface.blit(fg, (x, y))


def draw_pixel_button_bezel(surface, rect, face_rgb, bezel_lt_rgb, bezel_dk_rgb, border_rgb, thick=4):
    """Flat retro button with light top-left / dark bottom-right pixel frame."""
    t = thick
    lw = max(1, t // 2)
    bw = max(1, t // 2)
    x, y, w, h = rect.x, rect.y, rect.width, rect.height
    pygame.draw.rect(surface, face_rgb, rect)
    pygame.draw.rect(surface, border_rgb, rect, bw)
    pygame.draw.line(surface, bezel_lt_rgb, (x + t, y + t), (x + w - t - 1, y + t), lw)
    pygame.draw.line(surface, bezel_lt_rgb, (x + t, y + t), (x + t, y + h - t - 1), lw)
    pygame.draw.line(surface, bezel_dk_rgb, (x + w - t - 1, y + t), (x + w - t - 1, y + h - t - 1), lw)
    pygame.draw.line(surface, bezel_dk_rgb, (x + t, y + h - t - 1), (x + w - t - 1, y + h - t - 1), lw)


def draw_compact_health_bar(surface, x, y, width, height, health_ratio):
    hp = max(0.0, min(1.0, float(health_ratio)))
    bx = max(HUD_BAR_BORDER // 2, 2)
    outer = pygame.Rect(x, y, width, height)
    pygame.draw.rect(surface, THEME_BAR_BG_OUT, outer)
    inner = pygame.Rect(x + bx, y + bx, width - 2 * bx, height - 2 * bx)
    pygame.draw.rect(surface, THEME_BAR_BG_IN, inner)
    if hp > 1e-6:
        if hp <= 0.2:
            fill_col = THEME_BAR_FILL_LOW
        elif hp <= 0.45:
            fill_col = THEME_BAR_FILL_WARN
        else:
            fill_col = THEME_BAR_FILL_HI
        fw = max(2, int(round(inner.width * hp)))
        pygame.draw.rect(surface, fill_col, pygame.Rect(inner.x, inner.y, fw, inner.height))


def draw_button(rect, label, enabled=True):
    mouse_pos = pygame.mouse.get_pos()
    hovered = enabled and rect.collidepoint(mouse_pos)
    if not enabled:
        face = THEME_BTN_FACE_DIS
        border_rgb = THEME_BTN_BORDER_DIS
        text_color = THEME_BTN_TEXT_DIS
        lt_rgb = tuple(min(255, c + 18) for c in face[:3])
        dk_rgb = tuple(max(0, c - 10) for c in face[:3])
    else:
        face = THEME_BTN_FACE_HI if hovered else THEME_BTN_FACE
        border_rgb = THEME_BTN_BORDER
        text_color = THEME_BTN_TEXT
        lt_rgb = THEME_BTN_BEZEL_LT if hovered else (52, 90, 62)
        dk_rgb = THEME_BTN_BEZEL_DK
    draw_pixel_button_bezel(screen, rect, face, lt_rgb, dk_rgb, border_rgb, thick=max(6, int(round(5 * VIEW_SCALE))))
    lbl = render_pixel_text(label, text_color, font_menu)
    # Drop shadow chunk for pressed pixel look on label
    sh = render_pixel_text(label, THEME_BTN_BEZEL_DK, font_menu)
    lc = lbl.get_rect(center=rect.center)
    screen.blit(sh, (lc.x + max(2, int(round(VIEW_SCALE * 2))), lc.y + max(2, int(round(VIEW_SCALE * 2)))))
    screen.blit(lbl, lc)

running = True
game_over = False
paused = False
facing = "down"  # S key/front-facing direction
anim_index = 0.0
game_over_started_at = None

while running:
    # Draw background layers with parallax effect
    for i, layer in enumerate(background_layers):
        # Parallax speed: closer layers move faster
        parallax_speed = (i + 1) * 0.1
        offset_x = -player_pos[0] * parallax_speed
        offset_y = -player_pos[1] * parallax_speed
        
        # Tile the background to cover movement
        for x in range(-1, 2):
            for y in range(-1, 2):
                screen.blit(layer, (offset_x + x * WIDTH, offset_y + y * HEIGHT))
    
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and not game_over:
            paused = not paused

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if paused and resume_button.collidepoint(event.pos):
                paused = False
                continue
            if (paused or game_over) and restart_button.collidepoint(event.pos):
                player_health, score, game_over = reset_game()
                paused = False
                continue
            if (paused or game_over) and exit_button.collidepoint(event.pos):
                running = False
                continue

        if not game_over and not paused:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                shoot(mouse_pos)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                shoot(mouse_pos)

    keys = pygame.key.get_pressed()
    now = pygame.time.get_ticks()

    if not game_over and not paused and now >= next_powerup_spawn_at:
        spawn_powerup()
        next_powerup_spawn_at = now + random.randint(6500, 11000)

    if not game_over and not paused:
        prev_facing = facing
        moving = False
        if keys[pygame.K_w]:
            player_pos[1] -= player_speed
            facing = "up"
            moving = True
        if keys[pygame.K_s]:
            player_pos[1] += player_speed
            facing = "down"
            moving = True
        if keys[pygame.K_a]:
            player_pos[0] -= player_speed
            facing = "left"
            moving = True
        if keys[pygame.K_d]:
            player_pos[0] += player_speed
            facing = "right"
            moving = True

        if facing != prev_facing:
            anim_index = float(FACING_RANGES[facing][0])

        start_frame, end_frame = FACING_RANGES[facing]
        if moving:
            anim_index += ANIMATION_SPEED
            if anim_index > end_frame:
                anim_index = float(start_frame)
        else:
            anim_index = float(start_frame)

        player_rect = pygame.Rect(player_pos[0], player_pos[1], PLAYER_SIZE, PLAYER_SIZE)
        for pu in powerups[:]:
            if player_rect.colliderect(pu["rect"]):
                apply_powerup(pu["type"])
                powerups.remove(pu)

        # spawn zombies
        if random.randint(1, 50) == 1:
            spawn_zombie()

        # move zombies
        zombie_speed = min(3.8, 1 + (score * 0.028))  # slightly slower scaling + soft cap
        freeze_active = now < active_powerups["freeze"]
        for zombie in zombies:
            dx = player_pos[0] - zombie[0]
            dy = player_pos[1] - zombie[1]
            dist = math.sqrt(dx**2 + dy**2)

            if dist != 0 and not freeze_active:
                speed = zombie_speed * zombie[5]
                zombie[0] += (dx / dist) * speed
                zombie[1] += (dy / dist) * speed

            if zombie[2] == "red":
                zombie_sprite = red_enemy_sprite
            else:
                zombie_sprite = green_enemy_sprite
            if zombie_sprite is not None:
                zombie_rect = zombie_sprite.get_rect(center=(int(zombie[0]), int(zombie[1])))
                screen.blit(zombie_sprite, zombie_rect)
            else:
                pygame.draw.circle(screen, zombie[6], (int(zombie[0]), int(zombie[1])), zombie[4])

            # damage player
            if dist < ZOMBIE_CONTACT_DIST:
                if now >= active_powerups["shield"]:
                    player_health -= 0.2
                # Prevent zombies from sticking on top of player.
                if dist == 0:
                    angle = random.uniform(0, 2 * math.pi)
                    zombie[0] = player_pos[0] + math.cos(angle) * ZOMBIE_PUSH_DISTANCE
                    zombie[1] = player_pos[1] + math.sin(angle) * ZOMBIE_PUSH_DISTANCE
                else:
                    separation = ZOMBIE_PUSH_DISTANCE
                    zombie[0] = player_pos[0] - (dx / dist) * separation
                    zombie[1] = player_pos[1] - (dy / dist) * separation

        # move bullets
        for bullet in bullets:
            bullet[0] += bullet[2] * BULLET_SPEED
            bullet[1] += bullet[3] * BULLET_SPEED
            heavy = bullet[4] >= HEAVY_BULLET_DAMAGE
            draw_rotated_bullet(screen, bullet[0], bullet[1], bullet[2], bullet[3], heavy)

        # collision detection + score
        for bullet in bullets[:]:
            bullet_used = False
            heavy = bullet[4] >= HEAVY_BULLET_DAMAGE
            hit_r = bullet_hit_radius_for_heavy(heavy)
            for powerup in powerups[:]:
                if powerup["rect"].collidepoint(bullet[0], bullet[1]):
                    apply_powerup(powerup["type"])
                    powerups.remove(powerup)
                    bullets.remove(bullet)
                    bullet_used = True
                    break
            if bullet_used:
                continue

            b_dmg = bullet[4]
            for zombie in zombies[:]:
                dist = math.sqrt((bullet[0]-zombie[0])**2 + (bullet[1]-zombie[1])**2)
                if dist < zombie[4] + hit_r:
                    bullets.remove(bullet)
                    zombie[3] -= b_dmg
                    if zombie[3] <= 0:
                        zombies.remove(zombie)
                        score += 1
                    break

        # check game over
        if player_health <= 0:
            if not game_over:
                game_over_started_at = now
            game_over = True

    # draw animated player sprite; use last sheet icon as fallen pose on death.
    if game_over:
        current_frame = fallen_player_frame
    else:
        current_frame = player_frames[int(anim_index)]
    screen.blit(current_frame, (int(player_pos[0]), int(player_pos[1])))
    if now < active_powerups["shield"]:
        pygame.draw.circle(screen, THEME_SHIELD_RING, (int(player_pos[0] + PLAYER_SIZE // 2), int(player_pos[1] + PLAYER_SIZE // 2)), PLAYER_SIZE // 2 + SHIELD_RING_PAD, 2)

    # draw straight aiming pointer line
    target_pos = get_aim_target(mouse_pos)
    px, py = player_pos[0] + PLAYER_SIZE // 2, player_pos[1] + PLAYER_SIZE // 2  # player center
    dx = target_pos[0] - px
    dy = target_pos[1] - py
    dist = math.sqrt(dx**2 + dy**2)
    if dist != 0:
        ux = dx / dist
        uy = dy / dist
        for i in range(0, AIM_LINE_LENGTH + 1, AIM_LINE_STEP):
            dot_x = px + ux * i
            dot_y = py + uy * i
            pygame.draw.circle(screen, THEME_AIM, (int(dot_x), int(dot_y)), AIM_DOT_RADIUS)
        if not game_over:
            bow_angle = -math.degrees(math.atan2(dy, dx)) + BOW_FRONT_OFFSET_DEG
            rotated_bow = pygame.transform.rotozoom(bow_sprite_base, bow_angle, 1)
            bow_rect = rotated_bow.get_rect(center=(int(px), int(py)))
            screen.blit(rotated_bow, bow_rect)

    # draw gun pointer/crosshair at mouse position
    mx, my = mouse_pos
    ch_t = max(2, int(round(2 * VIEW_SCALE)))
    pygame.draw.circle(screen, THEME_AIM, (mx, my), CROSSHAIR_RING, ch_t)
    pygame.draw.line(screen, THEME_AIM, (mx - CROSSHAIR_HALF, my), (mx + CROSSHAIR_HALF, my), ch_t)
    pygame.draw.line(screen, THEME_AIM, (mx, my - CROSSHAIR_HALF), (mx, my + CROSSHAIR_HALF), ch_t)

    # draw power-ups
    for powerup in powerups:
        if powerup["type"] == "shield" and shield_powerup_sprite is not None:
            draw_animated_shield_powerup(screen, shield_powerup_sprite, powerup["rect"], now)
        else:
            color = POWERUP_COLORS[powerup["type"]]
            pygame.draw.rect(screen, color, powerup["rect"])

    # draw health / score: top-left stripe only (outline pixel text + compact bar)
    hud_pad = max(10, int(round(12 * VIEW_SCALE)))
    hud_row_gap = max(4, int(round(6 * VIEW_SCALE)))
    lbl_hp = "HP"

    score_line = f"Score: {score}"
    blit_outline_pixel_text(screen, score_line, (hud_pad, hud_pad), THEME_HUD)
    score_row_h = font_hud.render(score_line, False, THEME_HUD).get_height()
    hp_row_top = hud_pad + score_row_h + hud_row_gap

    blit_outline_pixel_text(screen, lbl_hp, (hud_pad, hp_row_top), THEME_HUD)
    lbl_w = font_hud.render(lbl_hp, False, THEME_HUD).get_width()
    gap_lab_bar = max(8, int(round(10 * VIEW_SCALE)))
    num_gap = max(10, int(round(12 * VIEW_SCALE)))
    num_str = str(int(round(player_health)))
    num_w_est = font_hud.render(num_str, False, THEME_HEALTH_NUM).get_width() + int(round(VIEW_SCALE * 6))
    bar_left = hud_pad + lbl_w + gap_lab_bar
    bar_cap = HUD_BAR_MAX_WIDTH
    bar_w = min(bar_cap, WIDTH - hud_pad - bar_left - num_gap - num_w_est - 6)
    bar_w = max(64, bar_w)

    lbl_h_h = font_hud.render(lbl_hp, False, THEME_HUD).get_height()
    bar_y = hp_row_top + max(0, (lbl_h_h - HUD_BAR_HEIGHT) // 2)
    draw_compact_health_bar(screen, bar_left, bar_y, bar_w, HUD_BAR_HEIGHT, player_health / 100.0)

    num_h = font_hud.render(num_str, False, THEME_HEALTH_NUM).get_height()
    num_y = hp_row_top + max(0, (lbl_h_h - num_h) // 2)
    blit_outline_pixel_text(screen, num_str, (bar_left + bar_w + num_gap, num_y), THEME_HEALTH_NUM, outline_rgb=(10, 18, 12))

    # game over screen
    if game_over or paused:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill(THEME_OVERLAY)
        screen.blit(overlay, (0, 0))

    if game_over:
        if game_over_started_at is None:
            game_over_started_at = now
        game_over_elapsed = now - game_over_started_at
        show_popup = game_over_elapsed < GAME_OVER_POP_MS
        show_menu = game_over_elapsed >= (GAME_OVER_POP_MS + GAME_OVER_GAP_MS)

        if show_popup:
            blit_outline_centered(
                screen, "GAME OVER", (WIDTH // 2, HEIGHT // 2 - int(22 * VIEW_SCALE)), THEME_DANGER, outline_rgb=THEME_OUTLINE_DANGER
            )
        elif show_menu:
            blit_outline_centered(screen, f"Final Score: {score}", (WIDTH // 2, MENU_SUB_CENTER_Y), THEME_HUD)
            draw_button(resume_button, "Resume", enabled=False)
            draw_button(restart_button, "Restart")
            draw_button(exit_button, "Exit")
    elif paused:
        blit_outline_centered(screen, "PAUSED", (WIDTH // 2, MENU_TITLE_CENTER_Y), THEME_HUD)
        draw_button(resume_button, "Resume")
        draw_button(restart_button, "Restart")
        draw_button(exit_button, "Exit")

    pygame.display.update()
    clock.tick(60)

pygame.quit()