import pygame
import numpy as np
import math
import random
from collections import deque

# ================= CONSTANTS =================
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 800
FPS = 60

# Guitar geometry
NECK_X = 200
NECK_Y = 250
NECK_WIDTH = 800
NECK_HEIGHT = 300
NECK_BORDER_RADIUS = 15

# String layout
STRING_COUNT = 6
STRING_SPACING = 40
STRING_START_OFFSET = 40
STRING_MARGIN = 50
FRET_COUNT = 6
FRET_SPACING = 110

# Control panel
CONTROL_PANEL_X = 1050
CONTROL_PANEL_Y = 100
CONTROL_PANEL_WIDTH = 300
CONTROL_PANEL_HEIGHT = 600

# Performance HUD
HUD_X = 50
HUD_Y = 50
HUD_WIDTH = 350
HUD_HEIGHT = 150

# Visual settings
MAX_PARTICLES = 50
PARTICLES_PER_PLUCK = 8
GLOW_DECAY_RATE = 2
VIBRATION_DECAY = 0.95

# Audio settings
MAX_POLYPHONY = 8
MASTER_VOLUME = 0.7
STRUM_DELAY = 40

# ================= INIT =================
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

WIDTH, HEIGHT = SCREEN_WIDTH, SCREEN_HEIGHT
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎸 Cinematic Virtual Guitar Studio")

# Fonts
title_font = pygame.font.SysFont("segoe ui", 28, bold=True)
hud_font = pygame.font.SysFont("consolas", 18)
control_font = pygame.font.SysFont("segoe ui", 14)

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

CHORDS = {
    "C": [0, 3, 2, 0, 1, 0],
    "G": [3, 2, 0, 0, 0, 3],
    "Am": [0, 0, 2, 2, 1, 0],
    "F": [1, 3, 3, 2, 1, 1]
}

# ================= AUDIO =================
def generate_sound(freq, duration=2.0):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)
    
    # Richer harmonics for realistic guitar sound
    wave = (np.sin(2 * np.pi * freq * t) * 0.6 +
            np.sin(4 * np.pi * freq * t) * 0.3 +
            np.sin(6 * np.pi * freq * t) * 0.1)
    
    envelope = np.exp(-2.5 * t)
    wave *= envelope
    wave /= np.max(np.abs(wave))
    
    mono = (wave * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono))
    
    return pygame.sndarray.make_sound(stereo)

sound_cache = {}

def play_freq(freq, volume_scale=1.0):
    key = round(freq, 2)
    if key not in sound_cache:
        sound_cache[key] = generate_sound(freq)
    
    # Create a copy to set volume without affecting cached version
    sound = sound_cache[key]
    channel = sound.play()
    if channel:
        # Set volume on the channel instead of the sound object
        channel.set_volume(min(1.0, volume_scale))
    return channel

# ================= VISUAL EFFECTS =================
class Particle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-3, -1)
        self.life = 1.0
        self.color = (random.randint(100, 255), random.randint(50, 150), random.randint(0, 100))
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= 0.02
        
    def draw(self, screen):
        if self.life > 0:
            alpha = int(self.life * 255)
            size = int(3 * self.life)
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

class StringVibration:
    def __init__(self, string_index):
        self.string_index = string_index
        self.amplitude = 20
        self.frequency = 0.3
        self.phase = 0
        self.decay = VIBRATION_DECAY
        
    def update(self):
        self.amplitude *= self.decay
        self.phase += self.frequency
        
    def get_offset(self, x):
        return self.amplitude * math.sin(self.phase + x * 0.01)
        
    def is_alive(self):
        return self.amplitude > 0.1

# ================= UI LAYOUT =================
class AmbientLight:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT // 2)
        self.radius = random.randint(50, 150)
        self.base_alpha = random.randint(10, 30)
        self.pulse_speed = random.uniform(0.02, 0.05)
        self.phase = random.uniform(0, 2 * math.pi)
        
    def get_alpha(self, time):
        return int(self.base_alpha + 10 * math.sin(self.phase + time * self.pulse_speed))

class CinematicGuitarUI:
    def __init__(self):
        self.fret = 0
        self.active_sounds = {}
        self.particles = []
        self.vibrations = {}
        self.waveform_data = deque(maxlen=200)
        self.ambient_lights = [AmbientLight() for _ in range(3)]
        
        # Guitar neck dimensions using constants
        self.neck_x = NECK_X
        self.neck_y = NECK_Y
        self.neck_width = NECK_WIDTH
        self.neck_height = NECK_HEIGHT
        
        # String positions using constants
        self.string_y = [self.neck_y + STRING_START_OFFSET + i * STRING_SPACING for i in range(STRING_COUNT)]
        self.string_x1 = self.neck_x + STRING_MARGIN
        self.string_x2 = self.neck_x + self.neck_width - STRING_MARGIN
        
        # Control panel using constants
        self.control_panel_x = CONTROL_PANEL_X
        self.control_panel_y = CONTROL_PANEL_Y
        
        # Performance HUD using constants
        self.hud_x = HUD_X
        self.hud_y = HUD_Y
        
        # Visual settings using constants
        self.glow_intensity = 0
        self.active_string = -1
        self.time = 0
        
    def draw_cinematic_background(self):
        # Dark studio background with gradient
        for i in range(HEIGHT):
            color_value = int(10 + (20 * i / HEIGHT))
            color = (color_value // 2, color_value // 3, color_value)
            pygame.draw.line(screen, color, (0, i), (WIDTH, i))
        
        # Stable ambient lighting effects
        for light in self.ambient_lights:
            alpha = light.get_alpha(self.time)
            color = (alpha, alpha, alpha + 10)
            
            for r in range(light.radius, 0, -5):
                fade = int(alpha * (r / light.radius))
                pygame.draw.circle(screen, (fade, fade, fade + 5), (light.x, light.y), r)
    
    def draw_guitar_neck(self):
        # Main neck body with wood texture effect
        neck_rect = pygame.Rect(self.neck_x, self.neck_y, self.neck_width, self.neck_height)
        
        # Wood gradient
        for i in range(self.neck_height):
            color_value = 40 + int(20 * math.sin(i * 0.05))
            color = (color_value, int(color_value * 0.6), int(color_value * 0.3))
            pygame.draw.line(screen, color, 
                           (self.neck_x, self.neck_y + i), 
                           (self.neck_x + self.neck_width, self.neck_y + i))
        
        # Neck border with metallic finish
        pygame.draw.rect(screen, (80, 60, 40), neck_rect, border_radius=NECK_BORDER_RADIUS)
        pygame.draw.rect(screen, (120, 90, 60), neck_rect, 3, border_radius=NECK_BORDER_RADIUS)
        
        # Frets with metallic reflection
        for i in range(1, FRET_COUNT + 1):
            x = self.string_x1 + i * FRET_SPACING
            # Fret body
            pygame.draw.line(screen, (180, 180, 190), (x, self.neck_y), (x, self.neck_y + self.neck_height), 4)
            # Fret highlight
            pygame.draw.line(screen, (220, 220, 230), (x, self.neck_y), (x, self.neck_y + self.neck_height), 1)
        
        # Fret markers (mother of pearl effect)
        marker_positions = [3, 5, 7, 9, 12]
        for fret_num in marker_positions:
            if fret_num <= FRET_COUNT:
                x = self.string_x1 + fret_num * FRET_SPACING
                y = self.neck_y + self.neck_height // 2
                # Glow effect
                for r in range(15, 5, -2):
                    alpha = 50 - r * 3
                    pygame.draw.circle(screen, (alpha, alpha, alpha + 20), (x, y), r)
                pygame.draw.circle(screen, (200, 200, 220), (x, y), 8)
    
    def draw_strings(self):
        for i, y in enumerate(self.string_y):
            # Check for vibration effect
            vibration = self.vibrations.get(i)
            
            if vibration and vibration.is_alive():
                # Draw vibrating string
                points = []
                for x in range(self.string_x1, self.string_x2, 5):
                    offset = vibration.get_offset(x)
                    points.append((x, y + offset))
                
                if len(points) > 1:
                    # Glowing effect for vibrating string
                    color = (255, 200, 100) if i == self.active_string else (200, 200, 200)
                    pygame.draw.lines(screen, color, False, points, 3)
                    
                    # Outer glow
                    glow_color = (255, 150, 50) if i == self.active_string else (150, 150, 150)
                    pygame.draw.lines(screen, glow_color, False, points, 6)
            else:
                # Static string with metallic appearance
                string_color = (220, 220, 230) if i == self.active_string else (180, 180, 190)
                pygame.draw.line(screen, string_color, (self.string_x1, y), (self.string_x2, y), 2)
                
                # String highlight
                highlight_y = y - 1
                pygame.draw.line(screen, (240, 240, 250), (self.string_x1, highlight_y), (self.string_x2, highlight_y), 1)
            
            # String labels
            label = hud_font.render(STRINGS[i][0], True, (150, 150, 160))
            screen.blit(label, (self.string_x1 - 30, y - 10))
    
    def draw_control_panel(self):
        # Panel background
        panel_rect = pygame.Rect(self.control_panel_x, self.control_panel_y, CONTROL_PANEL_WIDTH, CONTROL_PANEL_HEIGHT)
        pygame.draw.rect(screen, (25, 25, 35), panel_rect, border_radius=10)
        pygame.draw.rect(screen, (60, 60, 80), panel_rect, 2, border_radius=10)
        
        # Title
        title = title_font.render("CONTROL PANEL", True, (200, 200, 220))
        screen.blit(title, (self.control_panel_x + 50, self.control_panel_y + 20))
        
        # Knobs and controls
        controls = [
            ("VOLUME", 150, 100),
            ("GAIN", 150, 180),
            ("TONE", 150, 260),
            ("REVERB", 150, 340)
        ]
        
        for name, x, y in controls:
            # Knob background
            pygame.draw.circle(screen, (40, 40, 50), (x, y), 25)
            pygame.draw.circle(screen, (80, 80, 100), (x, y), 25, 2)
            
            # Knob indicator
            angle = self.time * 0.02
            indicator_x = x + int(20 * math.cos(angle))
            indicator_y = y + int(20 * math.sin(angle))
            pygame.draw.circle(screen, (255, 200, 100), (indicator_x, indicator_y), 4)
            
            # Label
            label = control_font.render(name, True, (150, 150, 170))
            screen.blit(label, (x - 30, y + 35))
        
        # Effects switches
        effects_y = 450
        effects = ["DISTORTION", "CHORUS", "DELAY"]
        for i, effect in enumerate(effects):
            y = effects_y + i * 40
            # Switch background
            switch_rect = pygame.Rect(self.control_panel_x + 20, y, 260, 30)
            pygame.draw.rect(screen, (40, 40, 50), switch_rect, border_radius=5)
            pygame.draw.rect(screen, (60, 60, 80), switch_rect, 1, border_radius=5)
            
            # Effect name
            label = control_font.render(effect, True, (120, 120, 140))
            screen.blit(label, (self.control_panel_x + 30, y + 8))
    
    def draw_performance_hud(self):
        # HUD background
        hud_rect = pygame.Rect(self.hud_x, self.hud_y, HUD_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(screen, (15, 15, 25), hud_rect, border_radius=8)
        pygame.draw.rect(screen, (50, 50, 70), hud_rect, 1, border_radius=8)
        
        # Current fret display
        fret_text = title_font.render(f"FRET: {self.fret}", True, (100, 200, 255))
        screen.blit(fret_text, (self.hud_x + 20, self.hud_y + 20))
        
        # Active chord display
        chord_text = hud_font.render("CHORD: NONE", True, (150, 150, 170))
        screen.blit(chord_text, (self.hud_x + 20, self.hud_y + 60))
        
        # Waveform visualization
        if len(self.waveform_data) > 1:
            points = []
            for i, value in enumerate(self.waveform_data):
                x = self.hud_x + 20 + i * 1.5
                y = self.hud_y + 120 + int(value * 20)
                points.append((x, y))
            
            if len(points) > 1:
                pygame.draw.lines(screen, (100, 255, 150), False, points, 2)
    
    def draw_particles(self):
        for particle in self.particles[:]:
            particle.update()
            particle.draw(screen)
            if particle.life <= 0:
                self.particles.remove(particle)
    
    def add_particle_effect(self, x, y):
        # Limit particle count to prevent performance issues
        if len(self.particles) < MAX_PARTICLES:
            for _ in range(PARTICLES_PER_PLUCK):
                if len(self.particles) < MAX_PARTICLES:
                    self.particles.append(Particle(x, y))
    
    def update_vibrations(self):
        for key in list(self.vibrations.keys()):
            self.vibrations[key].update()
            if not self.vibrations[key].is_alive():
                del self.vibrations[key]
    
    def update(self, delta_time):
        self.time += delta_time
        self.glow_intensity = max(0, self.glow_intensity - GLOW_DECAY_RATE * delta_time * 60)
        self.update_vibrations()
        
        # Update waveform data with actual audio activity
        if self.glow_intensity > 0:
            # Generate realistic waveform based on current activity
            amplitude = self.glow_intensity / 100
            wave_value = amplitude * math.sin(self.time * 0.3) * (1 + 0.3 * random.random())
            self.waveform_data.append(wave_value)
        else:
            # Decay to zero when no activity
            if len(self.waveform_data) > 0:
                last_val = self.waveform_data[-1]
                self.waveform_data.append(last_val * 0.9)

class StrumEvent:
    def __init__(self, direction="down"):
        self.direction = direction
        self.strings = list(range(STRING_COUNT)) if direction == "down" else list(reversed(range(STRING_COUNT)))
        self.current_index = 0
        self.last_strum_time = 0
        self.strum_delay = STRUM_DELAY
        self.active = True
        
    def update(self, current_time):
        if not self.active:
            return None
            
        if current_time - self.last_strum_time >= self.strum_delay:
            if self.current_index < len(self.strings):
                string_to_play = self.strings[self.current_index]
                self.current_index += 1
                self.last_strum_time = current_time
                return string_to_play
            else:
                self.active = False
        return None

# ================= PLAY LOGIC =================
class GuitarController:
    def __init__(self, ui):
        self.ui = ui
        self.active_sounds = {}
        self.strum_events = []
        self.max_polyphony = MAX_POLYPHONY
        self.master_volume = MASTER_VOLUME
        
    def pluck_string(self, index, fret_override=None, volume_scale=1.0):
        if len(self.active_sounds) >= self.max_polyphony:
            # Remove oldest sound to prevent clipping
            oldest_key = next(iter(self.active_sounds))
            del self.active_sounds[oldest_key]
            
        base = STRINGS[index][1]
        f = fret_override if fret_override is not None else self.ui.fret
        freq = base * (2 ** (f / 12))
        
        # Apply volume scaling
        scaled_volume = min(1.0, volume_scale * self.master_volume)
        
        channel = play_freq(freq, scaled_volume)
        if channel:
            self.active_sounds[f"{index}_{fret_override}"] = channel
        
        # Visual feedback
        self.ui.active_string = index
        self.ui.glow_intensity = 100
        self.ui.vibrations[index] = StringVibration(index)
        
        # Add particle effect at string position
        string_y = self.ui.string_y[index]
        self.ui.add_particle_effect(self.ui.string_x1 + 100, string_y)
    
    def strum(self, direction="down"):
        # Non-blocking strum using event system
        self.strum_events.append(StrumEvent(direction))
    
    def update_strums(self):
        current_time = pygame.time.get_ticks()
        for strum_event in self.strum_events[:]:
            string_to_play = strum_event.update(current_time)
            if string_to_play is not None:
                self.pluck_string(string_to_play)
            elif not strum_event.active:
                self.strum_events.remove(strum_event)
    
    def cleanup_finished_sounds(self):
        # Remove finished channels from active_sounds
        finished_keys = []
        for key, channel in self.active_sounds.items():
            if not channel.get_busy():
                finished_keys.append(key)
        
        for key in finished_keys:
            del self.active_sounds[key]
    
    def play_chord(self, name):
        if name in CHORDS:
            shape = CHORDS[name]
            for i, f in enumerate(shape):
                if f > 0:  # Only play non-muted strings
                    self.pluck_string(i, f, 0.6)  # Lower volume for chords

# ================= MAIN =================
def main():
    ui = CinematicGuitarUI()
    controller = GuitarController(ui)
    running = True
    
    # Delta time variables
    last_time = pygame.time.get_ticks()
    
    while running:
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - last_time) / 1000.0  # Convert to seconds
        last_time = current_time
        
        clock.tick(FPS)
        
        # Clear screen
        ui.draw_cinematic_background()
        ui.draw_guitar_neck()
        ui.draw_strings()
        ui.draw_control_panel()
        ui.draw_performance_hud()
        ui.draw_particles()
        
        # Update effects
        ui.update(delta_time)
        controller.update_strums()
        controller.cleanup_finished_sounds()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                
                # Fret selection
                if pygame.K_1 <= event.key <= pygame.K_6:
                    ui.fret = event.key - pygame.K_1
                
                # String playing
                if event.key in string_keys:
                    idx = string_keys.index(event.key)
                    controller.pluck_string(idx)
                
                # Strumming
                if event.key == pygame.K_UP:
                    controller.strum("up")
                if event.key == pygame.K_DOWN:
                    controller.strum("down")
                
                # Chords - use different keys to avoid conflict
                if event.key == pygame.K_q:  # Q for C chord
                    controller.play_chord("C")
                if event.key == pygame.K_w:  # W for G chord  
                    controller.play_chord("G")
                if event.key == pygame.K_e:  # E for Am chord
                    controller.play_chord("Am")
                if event.key == pygame.K_r:  # R for F chord
                    controller.play_chord("F")
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                # Check if clicking on strings
                for i, y in enumerate(ui.string_y):
                    if abs(my - y) < 15 and ui.string_x1 < mx < ui.string_x2:
                        controller.pluck_string(i)
                        break
        
        # Instructions
        instructions = [
            "A S D F G H = Strings",
            "1-6 = Frets | ↑↓ = Strum", 
            "Q/W/E/R = Chords (C/G/Am/F)",
            "Click strings to pluck"
        ]
        
        for i, text in enumerate(instructions):
            rendered = hud_font.render(text, True, (100, 100, 120))
            screen.blit(rendered, (50, HEIGHT - 120 + i * 25))
        
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()
