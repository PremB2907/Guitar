import pygame
import numpy as np
import math
import random
from collections import deque, OrderedDict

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

# Colors
COLORS = {
    'background': (10, 14, 31),
    'neck': (61, 40, 23),
    'fret': (192, 192, 192),
    'string_neutral': (180, 180, 190),
    'string_active': (255, 200, 100),
    'hud_bg': (15, 15, 25),
    'hud_border': (50, 50, 70),
    'text': (200, 200, 220),
    'accent_cyan': (0, 217, 255),
    'knob_base': (40, 40, 50),
    'knob_highlight': (80, 80, 100),
    'switch_off': (60, 60, 80),
    'switch_on': (100, 200, 100),
}

# String colors (warm to cool spectrum - matching corrected string order)
STRING_COLORS = [
    (150, 100, 200),  # Low E - Purple
    (100, 150, 255),  # A - Blue
    (100, 200, 100),  # D - Green
    (255, 200, 50),   # G - Yellow
    (255, 140, 50),   # B - Orange
    (220, 100, 100),  # High E - Red
]

# Music theory (Low E to High E - correct order)
STRINGS = [
    ("E", 82.41),   # String 6 (Low E, Bass)
    ("A", 110.00),  # String 5
    ("D", 146.83),  # String 4
    ("G", 196.00),  # String 3 (Middle G)
    ("B", 246.94),  # String 2
    ("E", 329.63)   # String 1 (High E, Treble)
]

# Professional chord library with metadata
CHORD_LIBRARY = {
    "A Minor": {
        "frets": [0, 0, 2, 2, 1, 0],
        "difficulty": "EASIEST",
        "description": "Natural minor, perfect for beginners",
        "color": (100, 150, 255)
    },
    "E Minor": {
        "frets": [0, 2, 2, 0, 0, 0],
        "difficulty": "EASIEST",
        "description": "Very guitar-friendly shape",
        "color": (150, 100, 200)
    },
    "C Major": {
        "frets": [0, 3, 2, 0, 1, 0],
        "difficulty": "EASY",
        "description": "Foundational chord in many songs",
        "color": (255, 200, 100)
    },
    "G Major": {
        "frets": [3, 2, 0, 0, 0, 3],
        "difficulty": "EASY",
        "description": "Popular progression chord",
        "color": (100, 200, 100)
    },
    "D Major": {
        "frets": [None, None, 0, 2, 3, 2],
        "difficulty": "INTERMEDIATE",
        "description": "Classic progression chord",
        "color": (255, 140, 50)
    },
    "F Major": {
        "frets": [1, 3, 3, 2, 1, 1],
        "difficulty": "INTERMEDIATE",
        "description": "Full barre chord, challenging",
        "color": (220, 100, 100)
    }
}

# Chord progressions
PROGRESSIONS = {
    "Classic Pop": ["C", "G", "Am", "F"],
    "Rock Anthem": ["G", "D", "Em", "C"],
    "Blues Basics": ["Am", "Em"],
    "Folk Foundation": ["G", "C", "D"]
}

# ================= INIT =================
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)

WIDTH, HEIGHT = SCREEN_WIDTH, SCREEN_HEIGHT
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎸 Advanced Cinematic Guitar Studio")

# Fonts
title_font = pygame.font.SysFont("segoe ui", 28, bold=True)
hud_font = pygame.font.SysFont("consolas", 18)
control_font = pygame.font.SysFont("segoe ui", 14)
small_font = pygame.font.SysFont("segoe ui", 12)

clock = pygame.time.Clock()

# ================= REAL-TIME DSP EFFECTS SYSTEM =================
class DSPEffects:
    """Real-time DSP effects for guitar sound processing"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.delay_buffer = np.zeros(int(sample_rate * 0.5))  # 500ms delay
        self.delay_index = 0
        self.delay_feedback = 0.3
        self.delay_mix = 0.2
        
        # Chorus parameters
        self.chorus_rate = 2.0  # Hz
        self.chorus_depth = 0.02  # seconds
        self.chorus_mix = 0.3
        self.chorus_phase = 0
        
        # Distortion parameters
        self.distortion_drive = 0.5
        self.distortion_tone = 0.5
        
    def apply_distortion(self, wave):
        """Apply soft clipping distortion"""
        if self.distortion_drive == 0:
            return wave
            
        # Soft clipping using tanh
        drive = 1 + self.distortion_drive * 10
        distorted = np.tanh(wave * drive)
        
        # Tone control (simple low-pass)
        if self.distortion_tone < 0.5:
            # Darker tone - more low-pass
            alpha = 0.1 + self.distortion_tone * 0.4
            distorted = self._low_pass(distorted, alpha)
        
        return distorted * (1 - self.distortion_drive * 0.3)
        
    def apply_delay(self, wave):
        """Apply digital delay effect"""
        if self.delay_mix == 0:
            return wave
            
        delayed = np.zeros_like(wave)
        delay_samples = int(self.sample_rate * 0.2)  # 200ms delay
        
        for i in range(len(wave)):
            # Read from delay buffer
            delay_idx = (self.delay_index - delay_samples) % len(self.delay_buffer)
            delayed_sample = self.delay_buffer[delay_idx]
            
            # Mix dry and wet signals
            delayed[i] = wave[i] * (1 - self.delay_mix) + delayed_sample * self.delay_mix
            
            # Write to delay buffer with feedback
            self.delay_buffer[self.delay_index] = wave[i] + delayed_sample * self.delay_feedback
            self.delay_index = (self.delay_index + 1) % len(self.delay_buffer)
            
        return delayed
        
    def apply_chorus(self, wave, time):
        """Apply chorus effect using modulated delay"""
        if self.chorus_mix == 0:
            return wave
            
        chorus = np.zeros_like(wave)
        modulation = self.chorus_depth * self.sample_rate
        
        for i in range(len(wave)):
            # LFO modulation
            lfo = np.sin(2 * np.pi * self.chorus_rate * time + i / self.sample_rate * 2 * np.pi * self.chorus_rate)
            delay_samples = int(modulation * lfo)
            
            # Clamp delay to prevent negative indices
            delay_samples = max(0, abs(delay_samples))
            
            # Simple delay for chorus
            if i > delay_samples:
                delayed_sample = wave[i - delay_samples]
            else:
                delayed_sample = wave[i]
                
            # Mix dry and wet
            chorus[i] = wave[i] * (1 - self.chorus_mix) + delayed_sample * self.chorus_mix
            
        return chorus
        
    def _low_pass(self, signal, alpha):
        """Simple low-pass filter"""
        filtered = np.zeros_like(signal)
        filtered[0] = signal[0]
        for i in range(1, len(signal)):
            filtered[i] = alpha * signal[i] + (1 - alpha) * filtered[i-1]
        return filtered
        
    def process(self, wave, time):
        """Apply all enabled effects in order"""
        processed = wave.copy()
        
        # Apply distortion first
        processed = self.apply_distortion(processed)
        
        # Apply delay
        processed = self.apply_delay(processed)
        
        # Apply chorus
        processed = self.apply_chorus(processed, time)
        
        return processed

# Global DSP effects processor
dsp_effects = DSPEffects()
# ================= OPTIMIZED AUDIO CACHE SYSTEM =================
class LRUSoundCache:
    """Optimized LRU cache using OrderedDict for O(1) operations"""
    
    def __init__(self, max_size=50):
        self.max_size = max_size
        self.cache = OrderedDict()  # OrderedDict provides O(1) LRU operations
        
    def get(self, key):
        """Get sound from cache, move to end (most recently used)"""
        if key in self.cache:
            # OrderedDict move_to_end() is O(1)
            self.cache.move_to_end(key)
            return self.cache[key]
        return None
        
    def put(self, key, sound):
        """Add sound to cache, evict oldest if needed"""
        if key in self.cache:
            # Update existing, move to end
            self.cache.move_to_end(key)
            self.cache[key] = sound
        else:
            # Add new, evict if at capacity
            if len(self.cache) >= self.max_size:
                # OrderedDict popitem(last=False) removes oldest in O(1)
                self.cache.popitem(last=False)
            
            self.cache[key] = sound
            
    def clear(self):
        """Clear all cached sounds"""
        self.cache.clear()
        
    def size(self):
        return len(self.cache)

# Initialize global optimized LRU cache
sound_cache = LRUSoundCache(max_size=50)

def generate_sound(freq, duration=2.0):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)
    
    # Richer harmonics for realistic guitar sound
    wave = (np.sin(2 * np.pi * freq * t) * 0.6 +
            np.sin(4 * np.pi * freq * t) * 0.3 +
            np.sin(6 * np.pi * freq * t) * 0.1)
    
    # Apply DSP effects for realism
    processed_wave = dsp_effects.process(wave, pygame.time.get_ticks() / 1000.0)
    
    # Exponential envelope
    envelope = np.exp(-2.5 * t)
    final_wave = processed_wave * envelope
    final_wave /= np.max(np.abs(final_wave))
    
    mono = (final_wave * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono))
    
    return pygame.sndarray.make_sound(stereo)

def play_freq(freq, volume_scale=1.0):
    """Play frequency with DSP-aware caching"""
    # Create cache key that includes DSP parameters
    dsp_state = (
        round(dsp_effects.distortion_drive, 2),
        round(dsp_effects.distortion_tone, 2),
        round(dsp_effects.delay_mix, 2),
        round(dsp_effects.chorus_mix, 2),
        round(dsp_effects.chorus_rate, 2)
    )
    cache_key = (round(freq, 2), dsp_state)
    
    # Try to get from LRU cache first
    sound = sound_cache.get(cache_key)
    if sound is None:
        # Generate new sound with current DSP settings and cache it
        sound = generate_sound(freq)
        sound_cache.put(cache_key, sound)
    
    channel = sound.play()
    if channel:
        channel.set_volume(min(1.0, volume_scale))
    return channel

# ================= OPTIMIZED PARTICLE SYSTEM =================
class ParticlePool:
    """Object pool for particles to avoid frequent allocation/deallocation"""
    
    def __init__(self, max_size=100):
        self.max_size = max_size
        self.available = []  # Available particles
        self.active = []     # Currently active particles
        
        # Pre-allocate particles
        for _ in range(max_size):
            self.available.append(Particle(0, 0))
            
    def get_particle(self, x, y):
        """Get a particle from the pool, or create new if pool empty"""
        if self.available:
            particle = self.available.pop()
            particle.reset(x, y)
            self.active.append(particle)
            return particle
        else:
            # Pool exhausted, create temporary particle
            particle = Particle(x, y)
            self.active.append(particle)
            return particle
            
    def return_particle(self, particle):
        """Return particle to pool"""
        if particle in self.active:
            self.active.remove(particle)
            if len(self.available) < self.max_size:
                self.available.append(particle)
                
    def update_and_draw(self, screen):
        """Update all active particles and return dead ones to pool"""
        for particle in self.active[:]:
            particle.update()
            if particle.is_alive():
                particle.draw(screen)
            else:
                self.return_particle(particle)
                
    def active_count(self):
        return len(self.active)

class Particle:
    def __init__(self, x, y):
        self.reset(x, y)
        
    def reset(self, x, y):
        """Reset particle to initial state"""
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

    def is_alive(self):
        return self.life > 0

class StringVibration:
    def __init__(self, string_index):
        self.string_index = string_index
        self.amplitude = 20
        self.frequency = 0.3
        self.phase = 0
        self.decay = VIBRATION_DECAY
        
        # Pre-calculate vibration points for performance
        self.vibration_points = []
        self.generate_vibration_template()
        
    def generate_vibration_template(self):
        """Pre-calculate x positions for vibration rendering"""
        # Adaptive sampling - fewer points for small amplitudes
        if self.amplitude < 5:
            step = 15  # Low detail for small vibrations
        elif self.amplitude < 15:
            step = 10  # Medium detail
        else:
            step = 5   # High detail for large vibrations
            
        self.vibration_points = list(range(250, 950, step))
        
    def update(self):
        self.amplitude *= self.decay
        self.phase += self.frequency
        
        # Regenerate template if amplitude changed significantly
        if len(self.vibration_points) == 0 or \
           (self.amplitude < 5 and len(self.vibration_points) > 100) or \
           (self.amplitude > 15 and len(self.vibration_points) < 100):
            self.generate_vibration_template()
        
    def get_offset(self, x):
        return self.amplitude * math.sin(self.phase + x * 0.01)
        
    def is_alive(self):
        return self.amplitude > 0.1

# ================= OPTIMIZED AMBIENT LIGHTING SYSTEM =================
class AmbientLightSprite:
    """Pre-rendered ambient light glow for performance"""
    
    def __init__(self, radius, base_alpha):
        self.radius = radius
        self.base_alpha = base_alpha
        self.surface = None
        self.pulse_speed = random.uniform(0.02, 0.05)
        self.phase = random.uniform(0, 2 * math.pi)
        self.create_glow_surface()
        
    def create_glow_surface(self):
        """Pre-render the glow effect once"""
        size = self.radius * 2 + 20  # Extra padding
        self.surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        
        # Create radial gradient glow
        for r in range(self.radius, 0, -3):
            fade = int(self.base_alpha * (r / self.radius))
            alpha = max(0, min(255, fade + 20))
            color = (alpha, alpha, alpha + 10, alpha // 2)
            pygame.draw.circle(self.surface, color, (center, center), r)
            
    def draw(self, screen, x, y, time):
        """Draw the glow with dynamic alpha"""
        if self.surface:
            # Calculate dynamic alpha based on time
            pulse_alpha = self.base_alpha + 10 * math.sin(self.phase + time * self.pulse_speed)
            alpha_factor = max(0.3, min(1.0, pulse_alpha / self.base_alpha))
            
            # Create temporary surface for alpha blending
            temp_surface = self.surface.copy()
            temp_surface.set_alpha(int(255 * alpha_factor))
            
            # Center the glow on the target position
            draw_x = x - self.surface.get_width() // 2
            draw_y = y - self.surface.get_height() // 2
            screen.blit(temp_surface, (draw_x, draw_y))

class AmbientLight:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT // 2)
        self.radius = random.randint(50, 150)
        self.base_alpha = random.randint(10, 30)
        self.sprite = AmbientLightSprite(self.radius, self.base_alpha)
        
    def draw(self, screen, time):
        """Draw optimized ambient light"""
        self.sprite.draw(screen, self.x, self.y, time)

# ================= CACHED RENDERING SYSTEM =================
class CachedRenderer:
    """Pre-render expensive visual elements for performance"""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.background_surface = None
        self.neck_surface = None
        self.needs_update = True
        
    def create_background_surface(self):
        """Pre-render the gradient background"""
        self.background_surface = pygame.Surface((self.screen_width, self.screen_height))
        
        # Dark studio background with gradient
        for i in range(self.screen_height):
            color_value = int(10 + (20 * i / self.screen_height))
            color = (color_value // 2, color_value // 3, color_value)
            pygame.draw.line(self.background_surface, color, (0, i), (self.screen_width, i))
        
        return self.background_surface
    
    def create_neck_surface(self, neck_x, neck_y, neck_width, neck_height):
        """Pre-render the guitar neck with wood texture"""
        self.neck_surface = pygame.Surface((neck_width, neck_height), pygame.SRCALPHA)
        
        # Wood gradient
        for i in range(neck_height):
            color_value = 40 + int(20 * math.sin(i * 0.05))
            color = (color_value, int(color_value * 0.6), int(color_value * 0.3))
            pygame.draw.line(self.neck_surface, color, (0, i), (neck_width, i))
        
        # Neck border
        neck_rect = pygame.Rect(0, 0, neck_width, neck_height)
        pygame.draw.rect(self.neck_surface, (80, 60, 40), neck_rect, border_radius=NECK_BORDER_RADIUS)
        pygame.draw.rect(self.neck_surface, (120, 90, 60), neck_rect, 3, border_radius=NECK_BORDER_RADIUS)
        
        # Frets
        for i in range(1, FRET_COUNT + 1):
            x = STRING_MARGIN + i * FRET_SPACING
            pygame.draw.line(self.neck_surface, COLORS['fret'], (x, 0), (x, neck_height), 4)
            pygame.draw.line(self.neck_surface, (220, 220, 230), (x, 0), (x, neck_height), 1)
        
        # Fret markers
        marker_positions = [3, 5, 7, 9, 12]
        for fret_num in marker_positions:
            if fret_num <= FRET_COUNT:
                x = STRING_MARGIN + fret_num * FRET_SPACING
                y = neck_height // 2
                for r in range(15, 5, -2):
                    alpha = 50 - r * 3
                    pygame.draw.circle(self.neck_surface, (alpha, alpha, alpha + 20), (x, y), r)
                pygame.draw.circle(self.neck_surface, (200, 200, 220), (x, y), 8)
        
        return self.neck_surface
# ================= NON-BLOCKING STRUM SYSTEM =================
class StrumEvent:
    def __init__(self, direction="down"):
        self.direction = direction
        if direction == "down":
            self.strings = list(range(STRING_COUNT))  # Low E to High E
        else:
            self.strings = list(reversed(range(STRING_COUNT)))  # High E to Low E
        self.strum_delay = STRUM_DELAY
        self.last_strum_time = 0
        self.current_string_index = 0
        self.active = True
        
    def update(self, current_time):
        """Update strum event and return next string to play, or None if done"""
        if not self.active:
            return None
            
        if current_time - self.last_strum_time >= self.strum_delay:
            if self.current_string_index < len(self.strings):
                # Time to play next string
                string_idx = self.strings[self.current_string_index]
                self.current_string_index += 1
                self.last_strum_time = current_time
                return string_idx
            else:
                # Strum complete
                self.active = False
                return None
        return None
# ================= ADVANCED UI COMPONENTS =================
class Knob:
    def __init__(self, x, y, label, min_val=0, max_val=100, initial=50):
        self.x = x
        self.y = y
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial
        self.radius = 25
        self.angle = self.value_to_angle(initial)
        self.dragging = False
        
    def value_to_angle(self, value):
        """Convert value to angle with arc range (270 degrees)"""
        normalized = (value - self.min_val) / (self.max_val - self.min_val)
        # Map to 270-degree arc (-135 to +135 degrees)
        return -3 * math.pi / 4 + normalized * (3 * math.pi / 2)
    
    def angle_to_value(self, angle):
        """Convert angle back to value with clamping"""
        # Clamp angle to 270-degree arc
        min_angle = -3 * math.pi / 4
        max_angle = 3 * math.pi / 4
        
        if angle < min_angle:
            angle = min_angle
        elif angle > max_angle:
            angle = max_angle
            
        # Convert to normalized value
        normalized = (angle - min_angle) / (max_angle - min_angle)
        return self.min_val + normalized * (self.max_val - self.min_val)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            dist = math.sqrt((mx - self.x)**2 + (my - self.y)**2)
            if dist <= self.radius:
                self.dragging = True
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            mx, my = event.pos
            # Calculate angle from center
            angle = math.atan2(my - self.y, mx - self.x)
            # Convert to value with arc limits
            self.value = self.angle_to_value(angle)
            self.angle = angle
            return True
        return False
    
    def draw(self, screen):
        # Knob background
        pygame.draw.circle(screen, COLORS['knob_base'], (self.x, self.y), self.radius)
        pygame.draw.circle(screen, COLORS['knob_highlight'], (self.x, self.y), self.radius, 2)
        
        # Draw arc range indicator (subtle)
        arc_rect = pygame.Rect(self.x - self.radius - 5, self.y - self.radius - 5, 
                              self.radius * 2 + 10, self.radius * 2 + 10)
        pygame.draw.arc(screen, (60, 60, 70), arc_rect, 
                        -3 * math.pi / 4, 3 * math.pi / 4, 2)
        
        # Indicator line
        end_x = self.x + int(self.radius * 0.8 * math.cos(self.angle))
        end_y = self.y + int(self.radius * 0.8 * math.sin(self.angle))
        pygame.draw.line(screen, COLORS['accent_cyan'], (self.x, self.y), (end_x, end_y), 3)
        
        # Label
        label_text = small_font.render(self.label, True, COLORS['text'])
        screen.blit(label_text, (self.x - 30, self.y + self.radius + 10))
        
        # Value display
        value_text = small_font.render(f"{int(self.value)}", True, COLORS['text'])
        screen.blit(value_text, (self.x - 15, self.y - self.radius - 20))

class ToggleSwitch:
    def __init__(self, x, y, label, width=60, height=30, initial=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.state = initial
        self.border_radius = 5
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.state = not self.state
                return True
        return False
    
    def draw(self, screen):
        # Switch background
        color = COLORS['switch_on'] if self.state else COLORS['switch_off']
        pygame.draw.rect(screen, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(screen, COLORS['knob_highlight'], self.rect, 2, border_radius=self.border_radius)
        
        # Label
        label_text = small_font.render(self.label, True, COLORS['text'])
        label_rect = label_text.get_rect(center=(self.rect.centerx, self.rect.centery))
        screen.blit(label_text, label_rect)

class WaveformWidget:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.data = deque(maxlen=200)
        
    def update(self, value):
        self.data.append(value)
        
    def draw(self, screen):
        # Background
        rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(screen, COLORS['hud_bg'], rect, border_radius=5)
        pygame.draw.rect(screen, COLORS['hud_border'], rect, 1, border_radius=5)
        
        # Waveform
        if len(self.data) > 1:
            points = []
            for i, value in enumerate(self.data):
                x = self.x + 5 + i * (self.width - 10) / len(self.data)
                y = self.y + self.height // 2 + int(value * self.height // 4)
                points.append((x, y))
            
            if len(points) > 1:
                pygame.draw.lines(screen, COLORS['accent_cyan'], False, points, 2)

# ================= MAIN APPLICATION CLASS =================
class AdvancedGuitarStudio:
    def __init__(self):
        self.fret = 0
        self.active_sounds = {}
        self.vibrations = {}
        self.ambient_lights = [AmbientLight() for _ in range(3)]
        self.time = 0
        self.active_chord = None
        self.recording = False
        
        # Strum system
        self.strum_events = []
        
        # Optimized particle system
        self.particle_pool = ParticlePool(max_size=100)
        
        # Cached rendering system
        self.renderer = CachedRenderer(WIDTH, HEIGHT)
        
        # Guitar neck dimensions
        self.neck_x = NECK_X
        self.neck_y = NECK_Y
        self.neck_width = NECK_WIDTH
        self.neck_height = NECK_HEIGHT
        
        # String positions
        self.string_y = [self.neck_y + STRING_START_OFFSET + i * STRING_SPACING for i in range(STRING_COUNT)]
        self.string_x1 = self.neck_x + STRING_MARGIN
        self.string_x2 = self.neck_x + self.neck_width - STRING_MARGIN
        
        # Control panel position
        self.control_panel_x = CONTROL_PANEL_X
        self.control_panel_y = CONTROL_PANEL_Y
        
        # Performance HUD position
        self.hud_x = HUD_X
        self.hud_y = HUD_Y
        
        # Initialize UI components
        self.init_ui_components()
        
        # Visual settings
        self.glow_intensity = 0
        self.active_string = -1
        
        # Waveform widget
        self.waveform = WaveformWidget(self.hud_x + 10, self.hud_y + 90, 330, 50)
        
        # Initialize cached surfaces
        self.renderer.create_background_surface()
        self.renderer.create_neck_surface(self.neck_x, self.neck_y, self.neck_width, self.neck_height)
        
    def init_ui_components(self):
        """Initialize all UI components"""
        # Control knobs
        self.volume_knob = Knob(
            self.control_panel_x + 50, 
            self.control_panel_y + 100, 
            "VOLUME", 0, 100, 70
        )
        
        self.gain_knob = Knob(
            self.control_panel_x + 150, 
            self.control_panel_y + 100, 
            "GAIN", 0, 100, 30
        )
        
        self.tone_knob = Knob(
            self.control_panel_x + 50, 
            self.control_panel_y + 180, 
            "TONE", 0, 100, 50
        )
        
        self.reverb_knob = Knob(
            self.control_panel_x + 150, 
            self.control_panel_y + 180, 
            "REVERB", 0, 100, 20
        )
        
        # Effect switches
        self.distortion_switch = ToggleSwitch(
            self.control_panel_x + 30, 
            self.control_panel_y + 280, 
            "DISTORTION"
        )
        
        self.chorus_switch = ToggleSwitch(
            self.control_panel_x + 100, 
            self.control_panel_y + 280, 
            "CHORUS"
        )
        
        self.delay_switch = ToggleSwitch(
            self.control_panel_x + 170, 
            self.control_panel_y + 280, 
            "DELAY"
        )
        
        # Preset buttons
        self.preset_buttons = []
        preset_names = ["CLEAN", "ROCK", "BLUES", "JAZZ"]
        for i, name in enumerate(preset_names):
            x = self.control_panel_x + 30 + (i % 2) * 90
            y = self.control_panel_y + 350 + (i // 2) * 40
            self.preset_buttons.append({
                'rect': pygame.Rect(x, y, 80, 30),
                'name': name,
                'active': i == 0
            })
    
    def update_dsp_parameters(self):
        """Update DSP effects based on UI controls"""
        # Update distortion parameters
        if self.distortion_switch.state:
            dsp_effects.distortion_drive = self.gain_knob.value / 100
            dsp_effects.distortion_tone = self.tone_knob.value / 100
        else:
            dsp_effects.distortion_drive = 0
            
        # Update delay parameters
        if self.delay_switch.state:
            dsp_effects.delay_mix = self.reverb_knob.value / 100
            dsp_effects.delay_feedback = 0.3
        else:
            dsp_effects.delay_mix = 0
            
        # Update chorus parameters
        if self.chorus_switch.state:
            dsp_effects.chorus_mix = self.tone_knob.value / 100
            dsp_effects.chorus_rate = 2.0 + (self.gain_knob.value / 100) * 3
        else:
            dsp_effects.chorus_mix = 0
    
    def draw_cinematic_background(self):
        """Draw cached background with optimized ambient lighting"""
        # Draw pre-rendered background
        if self.renderer.background_surface:
            screen.blit(self.renderer.background_surface, (0, 0))
        
        # Add optimized ambient lighting effects
        for light in self.ambient_lights:
            light.draw(screen, self.time)
    
    def draw_guitar_neck(self):
        """Draw cached guitar neck surface"""
        # Draw pre-rendered neck
        if self.renderer.neck_surface:
            screen.blit(self.renderer.neck_surface, (self.neck_x, self.neck_y))
    
    def draw_strings(self):
        for i, y in enumerate(self.string_y):
            # Check for vibration effect
            vibration = self.vibrations.get(i)
            
            if vibration and vibration.is_alive():
                # Draw vibrating string using pre-calculated points
                points = []
                for x in vibration.vibration_points:
                    offset = vibration.get_offset(x)
                    points.append((x, y + offset))
                
                if len(points) > 1:
                    color = STRING_COLORS[i] if i != self.active_string else COLORS['string_active']
                    pygame.draw.lines(screen, color, False, points, 3)
                    
                    # Outer glow
                    glow_color = tuple(min(255, c + 50) for c in color)
                    pygame.draw.lines(screen, glow_color, False, points, 6)
            else:
                # Static string with color variation
                string_color = STRING_COLORS[i] if i != self.active_string else COLORS['string_active']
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
        
        # Draw knobs
        self.volume_knob.draw(screen)
        self.gain_knob.draw(screen)
        self.tone_knob.draw(screen)
        self.reverb_knob.draw(screen)
        
        # Draw switches
        self.distortion_switch.draw(screen)
        self.chorus_switch.draw(screen)
        self.delay_switch.draw(screen)
        
        # Draw preset buttons
        for button in self.preset_buttons:
            color = COLORS['accent_cyan'] if button['active'] else COLORS['knob_base']
            pygame.draw.rect(screen, color, button['rect'], border_radius=5)
            pygame.draw.rect(screen, COLORS['knob_highlight'], button['rect'], 1, border_radius=5)
            
            text = small_font.render(button['name'], True, COLORS['text'])
            text_rect = text.get_rect(center=button['rect'].center)
            screen.blit(text, text_rect)
    
    def draw_performance_hud(self):
        # HUD background
        hud_rect = pygame.Rect(self.hud_x, self.hud_y, HUD_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(screen, COLORS['hud_bg'], hud_rect, border_radius=8)
        pygame.draw.rect(screen, COLORS['hud_border'], hud_rect, 1, border_radius=8)
        
        # Current fret display
        fret_text = title_font.render(f"FRET: {self.fret}", True, (100, 200, 255))
        screen.blit(fret_text, (self.hud_x + 20, self.hud_y + 20))
        
        # Active chord display
        chord_name = self.active_chord if self.active_chord else "NONE"
        chord_color = CHORD_LIBRARY.get(self.active_chord, {}).get('color', (150, 150, 170))
        chord_text = hud_font.render(f"CHORD: {chord_name}", True, chord_color)
        screen.blit(chord_text, (self.hud_x + 20, self.hud_y + 60))
        
        # Draw waveform widget
        self.waveform.draw(screen)
        
        # Polyphony counter
        voice_text = hud_font.render(f"VOICES: {len(self.active_sounds)}/{MAX_POLYPHONY}", True, (100, 255, 150))
        screen.blit(voice_text, (self.hud_x + 200, self.hud_y + 20))
    
    def draw_particles(self):
        """Draw particles using optimized pool system"""
        self.particle_pool.update_and_draw(screen)
    
    def add_particle_effect(self, x, y):
        """Add particles using optimized pool system"""
        for _ in range(PARTICLES_PER_PLUCK):
            if self.particle_pool.active_count() < MAX_PARTICLES:
                self.particle_pool.get_particle(x, y)
    
    def update_vibrations(self):
        for key in list(self.vibrations.keys()):
            self.vibrations[key].update()
            if not self.vibrations[key].is_alive():
                del self.vibrations[key]
    
    def update(self, delta_time):
        self.time += delta_time
        self.glow_intensity = max(0, self.glow_intensity - GLOW_DECAY_RATE * delta_time * 60)
        self.update_vibrations()
        
        # Update DSP parameters based on UI
        self.update_dsp_parameters()
        
        # Update waveform with actual audio activity
        if self.glow_intensity > 0:
            amplitude = self.glow_intensity / 100
            wave_value = amplitude * math.sin(self.time * 0.3) * (1 + 0.3 * random.random())
            self.waveform.update(wave_value)
        else:
            if len(self.waveform.data) > 0:
                last_val = self.waveform.data[-1]
                self.waveform.update(last_val * 0.9)
    
    def handle_ui_events(self, event):
        """Handle UI component events"""
        handled = False
        
        # Check knobs
        if self.volume_knob.handle_event(event):
            handled = True
        elif self.gain_knob.handle_event(event):
            handled = True
        elif self.tone_knob.handle_event(event):
            handled = True
        elif self.reverb_knob.handle_event(event):
            handled = True
        
        # Check switches
        elif self.distortion_switch.handle_event(event):
            handled = True
        elif self.chorus_switch.handle_event(event):
            handled = True
        elif self.delay_switch.handle_event(event):
            handled = True
        
        # Check preset buttons
        elif event.type == pygame.MOUSEBUTTONDOWN:
            for i, button in enumerate(self.preset_buttons):
                if button['rect'].collidepoint(event.pos):
                    # Deactivate all buttons
                    for b in self.preset_buttons:
                        b['active'] = False
                    # Activate clicked button
                    button['active'] = True
                    handled = True
                    break
        
        return handled
    
    def pluck_string(self, index, fret_override=None):
        if len(self.active_sounds) >= MAX_POLYPHONY:
            oldest_key = next(iter(self.active_sounds))
            del self.active_sounds[oldest_key]
            
        base = STRINGS[index][1]
        f = fret_override if fret_override is not None else self.fret
        freq = base * (2 ** (f / 12))
        
        scaled_volume = min(1.0, self.volume_knob.value / 100 * MASTER_VOLUME)
        
        channel = play_freq(freq, scaled_volume)
        if channel:
            self.active_sounds[f"{index}_{fret_override}"] = channel
        
        # Visual feedback
        self.active_string = index
        self.glow_intensity = 100
        self.vibrations[index] = StringVibration(index)
        
        # Add particle effect
        string_y = self.string_y[index]
        self.add_particle_effect(self.string_x1 + 100, string_y)
    
    def play_chord(self, name):
        if name in CHORD_LIBRARY:
            self.active_chord = name
            chord_data = CHORD_LIBRARY[name]
            shape = chord_data['frets']
            
            for i, f in enumerate(shape):
                if f is not None and f != 0:
                    self.pluck_string(i, f)
    
    def update_strums(self):
        """Update all active strum events"""
        current_time = pygame.time.get_ticks()
        for strum in self.strum_events[:]:
            string_idx = strum.update(current_time)
            if string_idx is not None:
                # Play the string returned by strum event
                self.pluck_string(string_idx)
            if not strum.active:
                self.strum_events.remove(strum)
    
    def start_strum(self, direction="down"):
        """Start a new non-blocking strum"""
        self.strum_events.append(StrumEvent(direction))

    def cleanup_finished_sounds(self):
        finished_keys = []
        for key, channel in self.active_sounds.items():
            if not channel.get_busy():
                finished_keys.append(key)
        
        for key in finished_keys:
            del self.active_sounds[key]
# ================= MAIN =================

def main():
    app = AdvancedGuitarStudio()
    running = True
    
    # Delta time variables
    last_time = pygame.time.get_ticks()
    
    # Input mappings
    string_keys = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f, pygame.K_g, pygame.K_h]
    chord_keys = {
        pygame.K_q: "A Minor",
        pygame.K_w: "E Minor", 
        pygame.K_e: "C Major",
        pygame.K_r: "G Major"
    }
    
    while running:
        current_time = pygame.time.get_ticks()
        delta_time = (current_time - last_time) / 1000.0
        last_time = current_time
        
        clock.tick(FPS)
        
        # Clear screen
        app.draw_cinematic_background()
        app.draw_guitar_neck()
        app.draw_strings()
        app.draw_control_panel()
        app.draw_performance_hud()
        app.draw_particles()
        
        # Update
        app.update(delta_time)
        app.update_strums()
        app.cleanup_finished_sounds()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                
                # Fret selection
                if pygame.K_1 <= event.key <= pygame.K_6:
                    app.fret = event.key - pygame.K_1
                
                # String playing
                elif event.key in string_keys:
                    idx = string_keys.index(event.key)
                    app.pluck_string(idx)
                    app.active_chord = None
                
                # Chords
                elif event.key in chord_keys:
                    app.play_chord(chord_keys[event.key])
                
                # Strumming (non-blocking)
                elif event.key == pygame.K_UP:
                    app.start_strum("up")
                elif event.key == pygame.K_DOWN:
                    app.start_strum("down")
            
            # Handle UI events
            if not app.handle_ui_events(event):
                # If UI didn't handle event, check for string clicks
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    for i, y in enumerate(app.string_y):
                        if abs(my - y) < 15 and app.string_x1 < mx < app.string_x2:
                            app.pluck_string(i)
                            app.active_chord = None
                            break
        
        # Instructions
        instructions = [
            "A S D F G H = Strings",
            "1-6 = Frets | ↑↓ = Strum", 
            "Q/W/E/R = Chords (Am/Em/C/G)",
            "Click strings or use UI controls"
        ]
        
        for i, text in enumerate(instructions):
            rendered = hud_font.render(text, True, (100, 100, 120))
            screen.blit(rendered, (50, HEIGHT - 120 + i * 25))
        
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()
