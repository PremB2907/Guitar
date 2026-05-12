import pygame
import numpy as np
import time

# ================= INIT =================
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎸 Virtual Guitar")

font = pygame.font.SysFont("consolas", 22)
clock = pygame.time.Clock()

# ================= MUSIC THEORY =================
STRINGS = [
    ("E", 82.41),
    ("A", 110.00),
    ("D", 146.83),
    ("G", 196.00),
    ("B", 246.94),
    ("E", 329.63)
]

string_keys = [pygame.K_a, pygame.K_s, pygame.K_d,
               pygame.K_f, pygame.K_g, pygame.K_h]

fret = 0

CHORDS = {
    "C": [0, 3, 2, 0, 1, 0],
    "G": [3, 2, 0, 0, 0, 3]
}

# ================= AUDIO =================
def generate_sound(freq, duration=1.8):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)

    wave = np.sin(2 * np.pi * freq * t)
    envelope = np.exp(-3 * t)
    wave *= envelope
    wave /= np.max(np.abs(wave))

    mono = (wave * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono))

    return pygame.sndarray.make_sound(stereo)

sound_cache = {}

def play_freq(freq):
    key = round(freq, 2)
    if key not in sound_cache:
        sound_cache[key] = generate_sound(freq)
    return sound_cache[key].play()

# ================= UI GEOMETRY =================
string_y = [120 + i * 45 for i in range(6)]
string_x1, string_x2 = 150, 850

# ================= STATE =================
active_sounds = {}

# ================= DRAW =================
def draw_guitar():
    screen.fill((18, 18, 18))

    # Neck
    pygame.draw.rect(screen, (70, 40, 20), (140, 90, 720, 280), border_radius=12)

    # Strings
    for i, y in enumerate(string_y):
        pygame.draw.line(screen, (200, 200, 200), (string_x1, y), (string_x2, y), 2)

    # Frets
    for i in range(1, 6):
        x = string_x1 + i * 120
        pygame.draw.line(screen, (120, 120, 120), (x, 90), (x, 370), 3)

    # Text
    screen.blit(font.render(f"FRET: {fret}", True, (255, 255, 255)), (30, 30))
    screen.blit(font.render("A S D F G H = Strings", True, (200, 200, 200)), (30, 70))
    screen.blit(font.render("1–5 = Frets | ↑ ↓ = Strum", True, (200, 200, 200)), (30, 100))
    screen.blit(font.render("C / G = Chords | Mouse Click = Pluck", True, (200, 200, 200)), (30, 130))

# ================= PLAY LOGIC =================
def pluck_string(index, fret_override=None):
    base = STRINGS[index][1]
    f = fret_override if fret_override is not None else fret
    freq = base * (2 ** (f / 12))
    play_freq(freq)

def strum(direction="down"):
    order = range(6) if direction == "down" else reversed(range(6))
    for i in order:
        pluck_string(i)
        time.sleep(0.04)

def play_chord(name):
    shape = CHORDS[name]
    for i, f in enumerate(shape):
        pluck_string(i, f)

# ================= LOOP =================
running = True

while running:
    clock.tick(60)
    draw_guitar()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if pygame.K_1 <= event.key <= pygame.K_5:
                fret = event.key - pygame.K_1

            if event.key in string_keys:
                idx = string_keys.index(event.key)
                pluck_string(idx)

            if event.key == pygame.K_UP:
                strum("up")
            if event.key == pygame.K_DOWN:
                strum("down")

            if event.key == pygame.K_c:
                play_chord("C")
            if event.key == pygame.K_g:
                play_chord("G")

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for i, y in enumerate(string_y):
                if abs(my - y) < 10:
                    pluck_string(i)

    pygame.display.flip()

pygame.quit()
