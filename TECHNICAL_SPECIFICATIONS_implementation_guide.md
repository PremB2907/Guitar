# 🎸 E-GUITAR STUDIO: TECHNICAL SPECIFICATIONS & IMPLEMENTATION GUIDE

**Companion Document to Master Prompt**  
**For: Python (Pygame), JavaScript (WebGL), and Game Engine Implementations**

---

## 🏗️ ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                      │
│  (Main Loop, Event Handling, Game State Management)          │
└─────────────────────────────────────────────────────────────┘
              ↓                    ↓                    ↓
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │   AUDIO ENGINE   │  │  VISUAL RENDERER │  │  INPUT HANDLER   │
    │                  │  │                  │  │                  │
    │ • Synthesis      │  │ • Neck/Strings   │  │ • Keyboard       │
    │ • Caching        │  │ • Particles      │  │ • Mouse          │
    │ • Polyphony Mgmt │  │ • Effects        │  │ • Validation     │
    │ • Volume Control │  │ • HUD/UI         │  │                  │
    └──────────────────┘  └──────────────────┘  └──────────────────┘
              ↓                    ↓                    ↓
┌─────────────────────────────────────────────────────────────┐
│                    PHYSICS & STATE SYSTEMS                   │
│  (Particle System, String Vibration, Animation)             │
└─────────────────────────────────────────────────────────────┘
              ↓                    ↓                    ↓
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │  MUSIC THEORY    │  │  CONFIGURATION   │  │  DATA STRUCTURES │
    │                  │  │                  │  │                  │
    │ • Frequencies    │  │ • Constants      │  │ • Note Cache     │
    │ • Chords         │  │ • Tuning Tables  │  │ • Audio Buffers  │
    │ • Scales         │  │ • UI Layouts     │  │ • Particle Pool  │
    └──────────────────┘  └──────────────────┘  └──────────────────┘
```

---

## 📐 DETAILED CONSTANT REFERENCE

### **Screen & Viewport**
```python
SCREEN_WIDTH = 1400              # 16:9 aspect ratio, full HD capable
SCREEN_HEIGHT = 800
TARGET_FPS = 60                  # 60 FPS = 16.67ms per frame
ASPECT_RATIO = 16/9              # Maintain for responsive design
```

### **Guitar Neck Geometry**
```python
NECK_X = 200                     # Left edge distance from screen
NECK_Y = 250                     # Top edge distance from screen
NECK_WIDTH = 800                 # Horizontal span
NECK_HEIGHT = 300                # Vertical span
NECK_BORDER_RADIUS = 15          # Rounded corners (px)

# Calculated from constants:
NECK_RIGHT = NECK_X + NECK_WIDTH = 1000
NECK_BOTTOM = NECK_Y + NECK_HEIGHT = 550
NECK_CENTER_X = NECK_X + NECK_WIDTH/2 = 600
NECK_CENTER_Y = NECK_Y + NECK_HEIGHT/2 = 400
```

### **String Configuration**
```python
STRING_COUNT = 6                 # Standard 6-string guitar
STRING_SPACING = 40              # Pixels between center lines
STRING_START_OFFSET = 40         # Top margin before first string
STRING_MARGIN = 50               # Left/right margins from neck edges

# String Y positions (calculated):
STRING_Y_POSITIONS = [
  NECK_Y + 40 + (0 * 40) = 290,   # String 1 (High E)
  NECK_Y + 40 + (1 * 40) = 330,   # String 2 (B)
  NECK_Y + 40 + (2 * 40) = 370,   # String 3 (G)
  NECK_Y + 40 + (3 * 40) = 410,   # String 4 (D)
  NECK_Y + 40 + (4 * 40) = 450,   # String 5 (A)
  NECK_Y + 40 + (5 * 40) = 490,   # String 6 (Low E)
]

STRING_X1 = NECK_X + 50 = 250    # Left end (nut)
STRING_X2 = NECK_X + 750 = 950   # Right end (bridge)
STRING_LENGTH = 700               # Pixel length
```

### **Fret Layout**
```python
FRET_COUNT = 6                   # Visible frets (0-5 + 1-5)
FRET_SPACING = 110               # Pixels between fret markers
FRET_WIDTH = 3                   # Visual thickness
FRET_MARKERS = [3, 5, 7, 9, 12]  # Inlay positions (professional standard)

# Fret X positions (calculated):
FRET_X_POSITIONS = [
  250 + (0 * 110) = 250,   # Nut (open position)
  250 + (1 * 110) = 360,   # Fret 1
  250 + (2 * 110) = 470,   # Fret 2
  250 + (3 * 110) = 580,   # Fret 3 (dot inlay)
  250 + (4 * 110) = 690,   # Fret 4
  250 + (5 * 110) = 800,   # Fret 5 (dot inlay)
]
```

### **Control Panel Layout**
```python
CONTROL_PANEL_X = 1050           # Right side positioning
CONTROL_PANEL_Y = 100            # Top margin
CONTROL_PANEL_WIDTH = 300
CONTROL_PANEL_HEIGHT = 600
CONTROL_PANEL_MARGIN = 15        # Internal padding

# Sub-sections:
VOLUME_SLIDER_HEIGHT = 150
EFFECTS_BUTTON_HEIGHT = 60 each
PRESET_BUTTONS_GRID = 2x3        # 2 cols, 3 rows
```

### **Performance HUD**
```python
HUD_X = 50                       # Top-left corner offset
HUD_Y = 50
HUD_WIDTH = 350
HUD_HEIGHT = 150
HUD_PADDING = 20
HUD_FONT_SIZE = 18 (monospace)
HUD_BORDER_RADIUS = 8
HUD_BACKGROUND_COLOR = (15, 15, 25, 204)  # RGBA with alpha
```

### **Visual Effects Parameters**
```python
# Particles
MAX_PARTICLES = 50               # Hard limit to prevent lag
PARTICLES_PER_PLUCK = 8          # Generated per string interaction
PARTICLE_LIFE_DECAY = 0.02       # Per frame (0-1 scale)
PARTICLE_GRAVITY = 0.1           # Downward acceleration
PARTICLE_VELOCITY_X = [-2, 2]    # Random range
PARTICLE_VELOCITY_Y = [-3, -1]   # Initial upward range

# Glow Effects
GLOW_DECAY_RATE = 2              # Per frame, 0-100 scale
MAX_GLOW_INTENSITY = 100         # Peak brightness
GLOW_RADIUS = 20                 # Halo size (px)

# String Vibration
VIBRATION_AMPLITUDE = 20         # Maximum deflection (px)
VIBRATION_FREQUENCY = 0.3        # Cycles per frame
VIBRATION_DECAY = 0.95           # Amplitude multiplier per frame
VIBRATION_MIN_THRESHOLD = 0.1    # Below this = dead
```

### **Audio Parameters**
```python
SAMPLE_RATE = 44100              # Hz (CD quality)
AUDIO_BITRATE = -16              # Signed 16-bit
AUDIO_CHANNELS = 2               # Stereo
AUDIO_BUFFER_SIZE = 512          # Frames per buffer

MAX_POLYPHONY = 8                # Simultaneous notes
MASTER_VOLUME = 0.7              # 0.0 to 1.0 (prevent clipping)
NOTE_DURATION = 2.0              # Seconds (with decay envelope)

STRUM_DELAY = 40                 # Milliseconds between strings
STRUM_MIN_DELAY = 20             # Fastest humanly possible
STRUM_MAX_DELAY = 100            # Slowest strumming

ENVELOPE_DECAY_RATE = 2.5        # Exponential envelope: exp(-2.5*t)
```

---

## 🎵 MUSIC THEORY DATA STRUCTURES

### **String Tuning (Standard E)**
```python
STRINGS = [
    ("E", 329.63),    # String 1 (High E, Treble)
    ("B", 246.94),    # String 2
    ("G", 196.00),    # String 3 (Middle G)
    ("D", 146.83),    # String 4
    ("A", 110.00),    # String 5
    ("E", 82.41)      # String 6 (Low E, Bass)
]

# Useful: String 6 (Low E) at 82.41 Hz is near human hearing limit
#         String 1 (High E) at 329.63 Hz is 4 octaves up
```

### **Frequency-to-Semitone Relationship**
```
Formula: frequency = base_frequency × 2^(fret_number / 12)

Semitone Multipliers:
  Fret 0: ×1.00      (Unison)
  Fret 1: ×1.059     (Minor 2nd)
  Fret 2: ×1.122     (Major 2nd)
  Fret 3: ×1.189     (Minor 3rd)
  Fret 4: ×1.260     (Major 3rd)
  Fret 5: ×1.335     (Perfect 4th)
  Fret 7: ×1.498     (Perfect 5th)
  Fret 12: ×2.0      (Octave)

Example: Low E (82.41 Hz) at 5th fret:
  82.41 × 2^(5/12) = 82.41 × 1.335 = 110.0 Hz = A note
```

### **Beginner Chord Library**
```python
BEGINNER_CHORDS = {
    "A Minor": {
        "frets": [0, 0, 2, 2, 1, 0],
        "difficulty": "EASIEST",
        "description": "Natural minor, start here"
    },
    "E Minor": {
        "frets": [0, 2, 2, 0, 0, 0],
        "difficulty": "EASIEST",
        "description": "Very guitar-friendly shape"
    },
    "C Major": {
        "frets": [0, 3, 2, 0, 1, 0],
        "difficulty": "EASY",
        "description": "Foundational, use in Am-C progression"
    },
    "G Major": {
        "frets": [3, 2, 0, 0, 0, 3],
        "difficulty": "EASY",
        "description": "Popular progression, G-D-Em-C"
    },
    "D Major": {
        "frets": [None, None, 0, 2, 3, 2],
        "difficulty": "INTERMEDIATE",
        "description": "Classic progression, D-A-Bm"
    },
    "F Major": {
        "frets": [1, 3, 3, 2, 1, 1],
        "difficulty": "INTERMEDIATE",
        "description": "Full barre chord, challenging for beginners"
    }
}

# Convention:
#   0 = open string (play it)
#   N = fret number to press
#   None/X = muted/don't play
```

### **Common Chord Progressions** (Loop-friendly)
```python
PROGRESSIONS = {
    "Am-C-F-G": ["Am", "C", "F", "G"],       # Classic
    "C-G-Am-F": ["C", "G", "Am", "F"],       # Very popular  
    "G-D-Em-C": ["G", "D", "Em", "C"],       # Modern hits
    "D-A-Bm": ["D", "A", "Bm"],              # Blues/rock
    "Am-Em": ["Am", "Em"],                   # Moody/atmospheric
}

# Loop: 4 quarter notes = 4 beats
#       Each chord holds 1-2 beats
#       ~120 BPM = 500ms per beat
```

---

## 💻 CODE STRUCTURE PATTERNS

### **Pygame Implementation Template**

```python
# ============ AUDIO ENGINE ============
class AudioSynthesizer:
    """Generates and manages synthetic guitar notes"""
    
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.note_cache = {}  # {frequency: pygame.mixer.Sound}
        self.active_channels = {}  # {note_id: pygame.mixer.Channel}
    
    def generate_note(self, frequency, duration=2.0):
        """Create harmonic-rich guitar tone"""
        # Multi-harmonic synthesis (fundamental + 2nd + 3rd harmonics)
        # Exponential envelope decay: exp(-2.5*t)
        # Return pygame.mixer.Sound object
        pass
    
    def play_note(self, frequency, volume=1.0, duration=2.0):
        """Queue note for playback, manage polyphony"""
        # Check MAX_POLYPHONY limit
        # Use cached note if available
        # Set volume on channel, not sound
        # Return channel object for lifetime tracking
        pass
    
    def stop_note(self, note_id):
        """Stop specific note playback"""
        pass
    
    def cleanup_finished(self):
        """Remove inactive channels from pool"""
        pass


# ============ VISUAL ENGINE ============
class GuitarNeckRenderer:
    """Renders the guitar neck with all visual elements"""
    
    def __init__(self, screen_surface):
        self.screen = screen_surface
        self.neck_rect = pygame.Rect(NECK_X, NECK_Y, NECK_WIDTH, NECK_HEIGHT)
    
    def draw_background(self):
        """Dark studio gradient background"""
        # Vertical gradient: dark blue → black
        # 30-40 discrete color steps
        # Optional: subtle noise overlay
        pass
    
    def draw_ambient_lights(self, time):
        """Pulsing ambient lighting effects"""
        # 3-5 light sources
        # Sine wave pulsing with varying phases
        # Radial gradient falloff
        pass
    
    def draw_neck(self):
        """Wood-textured guitar neck"""
        # Wood grain simulation with sine waves
        # Metallic border/highlight
        # Beveled appearance
        pass
    
    def draw_strings(self, vibrations):
        """6 strings with vibration animation"""
        # Base positions from STRING_Y_POSITIONS
        # Apply vibration offset: amplitude * sin(phase + x*0.01)
        # Color variation per string (E=red, A=orange, etc.)
        # Width scaling (thicker for lower strings)
        pass
    
    def draw_frets(self):
        """Fret markers with inlay dots"""
        # Vertical lines at FRET_X_POSITIONS
        # Metallic appearance
        # Inlay dots at professional positions [3, 5, 7, 9, 12]
        pass
    
    def draw_active_fret_indicator(self, fret_number):
        """Highlight currently selected fret"""
        # Bright glow at selected position
        # Clear when changed
        pass


# ============ PARTICLE SYSTEM ============
class Particle:
    """Individual particle for pluck effects"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)       # Horizontal velocity
        self.vy = random.uniform(-3, -1)      # Initial upward
        self.life = 1.0                       # Alpha, 0-1
        self.color = (
            random.randint(100, 255),         # R
            random.randint(50, 150),          # G
            random.randint(0, 100)            # B
        )
    
    def update(self):
        """Update position, velocity, lifetime"""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1                        # Gravity
        self.life -= 0.02                     # Fade out
    
    def draw(self, surface):
        """Render to screen if alive"""
        if self.life > 0:
            alpha = int(self.life * 255)
            size = int(3 * self.life)
            # Draw circle with alpha blending
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), size)
    
    def is_alive(self):
        return self.life > 0


class ParticleSystem:
    """Manages multiple particles"""
    
    def __init__(self, max_particles=50):
        self.particles = []
        self.max_particles = max_particles
    
    def emit(self, x, y, count=8):
        """Create particles at location"""
        for _ in range(count):
            if len(self.particles) < self.max_particles:
                self.particles.append(Particle(x, y))
    
    def update_and_draw(self, surface):
        """Update all particles, remove dead ones, render"""
        for particle in self.particles[:]:
            particle.update()
            if particle.is_alive():
                particle.draw(surface)
            else:
                self.particles.remove(particle)


# ============ STRING PHYSICS ============
class StringVibration:
    """Simulates vibrating string animation"""
    
    def __init__(self, string_index):
        self.string_index = string_index
        self.amplitude = 20                   # Max deflection (px)
        self.frequency = 0.3                  # Cycles per frame
        self.phase = 0                        # Current phase
        self.decay = 0.95                     # Amplitude multiplier
    
    def update(self):
        """Advance animation"""
        self.amplitude *= self.decay
        self.phase += self.frequency
    
    def get_offset(self, x_position):
        """Get Y offset at given X coordinate"""
        # Wave equation: A * sin(phase + k*x)
        return self.amplitude * math.sin(self.phase + x_position * 0.01)
    
    def is_alive(self):
        """Still visible above threshold"""
        return self.amplitude > 0.1


# ============ INPUT HANDLER ============
class InputProcessor:
    """Converts keyboard/mouse to game actions"""
    
    STRING_KEYS = {
        pygame.K_a: 0,  # High E
        pygame.K_s: 1,  # B
        pygame.K_d: 2,  # G
        pygame.K_f: 3,  # D
        pygame.K_g: 4,  # A
        pygame.K_h: 5   # Low E
    }
    
    FRET_KEYS = {
        pygame.K_1: 0,
        pygame.K_2: 1,
        pygame.K_3: 2,
        pygame.K_4: 3,
        pygame.K_5: 4,
        pygame.K_6: 5
    }
    
    CHORD_KEYS = {
        pygame.K_q: "C",
        pygame.K_w: "G",
        pygame.K_e: "Am",
        pygame.K_r: "F"
    }
    
    def process_keyboard(self, event):
        """Parse keyboard event to action"""
        # Return: {"action": "pluck_string", "string": 0, ...}
        pass
    
    def process_mouse(self, event, guitar_neck):
        """Parse mouse event to string pluck"""
        # Check if click within string hitbox (±15px vertical)
        # Return: {"action": "pluck_string", "string": N, ...}
        pass


# ============ MAIN APPLICATION ============
class CinematicGuitarStudio:
    """Main application controller"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        
        # Initialize subsystems
        self.audio = AudioSynthesizer()
        self.renderer = GuitarNeckRenderer(self.screen)
        self.particles = ParticleSystem(max_particles=MAX_PARTICLES)
        self.input = InputProcessor()
        
        # State
        self.current_fret = 0
        self.vibrations = {}  # {string_id: StringVibration}
        self.running = True
        self.time = 0
    
    def update(self, delta_time):
        """Update game state"""
        self.time += delta_time
        
        # Update vibrations
        for string_id in list(self.vibrations.keys()):
            self.vibrations[string_id].update()
            if not self.vibrations[string_id].is_alive():
                del self.vibrations[string_id]
        
        # Cleanup finished audio
        self.audio.cleanup_finished()
    
    def render(self):
        """Draw everything"""
        self.renderer.draw_background()
        self.renderer.draw_ambient_lights(self.time)
        self.renderer.draw_neck()
        self.renderer.draw_frets()
        self.renderer.draw_strings(self.vibrations)
        self.renderer.draw_active_fret_indicator(self.current_fret)
        self.particles.update_and_draw(self.screen)
        self.draw_hud()
        pygame.display.flip()
    
    def handle_input(self):
        """Process events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                action = self.input.process_keyboard(event)
                self.execute_action(action)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                action = self.input.process_mouse(event, self.renderer.neck_rect)
                self.execute_action(action)
    
    def execute_action(self, action):
        """Execute input action"""
        if action["action"] == "pluck_string":
            freq = self.calculate_frequency(
                action["string"],
                action.get("fret", self.current_fret)
            )
            self.audio.play_note(freq, volume=0.8)
            self.particles.emit(action["x"], action["y"])
            self.vibrations[action["string"]] = StringVibration(action["string"])
    
    def calculate_frequency(self, string_index, fret):
        """Convert string+fret to frequency"""
        base_freq = STRINGS[string_index][1]
        return base_freq * (2 ** (fret / 12))
    
    def run(self):
        """Main game loop"""
        last_time = pygame.time.get_ticks()
        
        while self.running:
            current_time = pygame.time.get_ticks()
            delta_time = (current_time - last_time) / 1000.0
            last_time = current_time
            
            self.handle_input()
            self.update(delta_time)
            self.render()
            self.clock.tick(TARGET_FPS)
        
        pygame.quit()


# ============ ENTRY POINT ============
if __name__ == "__main__":
    app = CinematicGuitarStudio()
    app.run()
```

---

## 🎨 COLOR PALETTE SPECIFICATIONS

### **Professional Studio Palette** (Hex + RGB)

```
PRIMARY COLORS:
  Deep Navy:        #0A0E1F  (10, 14, 31)    - Main background
  Charcoal Dark:    #1A1A2E  (26, 26, 46)    - Neck/panels
  Pitch Black:      #000000  (0, 0, 0)       - Bottom gradient

ACCENT COLORS:
  Neon Cyan:        #00D9FF  (0, 217, 255)   - Highlights, HUD
  Deep Cyan:        #0099CC  (0, 153, 204)   - Secondary glow
  Electric Blue:    #0066FF  (0, 102, 255)   - String plucks
  Warm Amber:       #FFB84D  (255, 184, 77)  - Low strings
  Golden Orange:    #FF7F50  (255, 127, 80)  - Mid strings
  Rich Red:         #CC0000  (204, 0, 0)     - High strings

WOOD TONES:
  Dark Wood:        #3D2817  (61, 40, 23)    - Neck body
  Medium Wood:      #5A3A1A  (90, 58, 26)    - Shading
  Light Wood:       #8B6F47  (139, 111, 71)  - Highlights

METAL TONES:
  Silver:           #C0C0C0  (192, 192, 192) - Frets
  Brushed Steel:    #707070  (112, 112, 112) - Borders
  Gold:             #FFD700  (255, 215, 0)   - Accents

NEON/GLOW:
  Bright Cyan:      #00FFFF  (0, 255, 255)   - Maximum glow
  Lime Green:       #00FF00  (0, 255, 0)     - Waveform
  Hot Pink:         #FF1493  (255, 20, 147)  - Alternative glow

NEUTRAL/UI:
  Light Gray:       #CCCCCC  (204, 204, 204) - Text
  Medium Gray:      #999999  (153, 153, 153) - Secondary text
  Dark Gray:        #333333  (51, 51, 51)    - Borders
```

### **String Color Mapping**

```python
STRING_COLORS = [
    (220, 100, 100),    # String 1 (High E) - Red
    (255, 140, 50),     # String 2 (B) - Orange
    (255, 200, 50),     # String 3 (G) - Yellow
    (100, 200, 100),    # String 4 (D) - Green
    (100, 150, 255),    # String 5 (A) - Blue
    (150, 100, 200)     # String 6 (Low E) - Purple
]

# Rationale: Warm (left) to cool (right) follows pitch spectrum
```

---

## 📊 PERFORMANCE PROFILING GUIDE

### **Frame Budget** (60 FPS = 16.67ms)

```
Time Allocation:
├─ Audio Processing (3-4ms)
│  ├─ Synthesis: 1-2ms
│  ├─ Mixing: 1ms
│  └─ Output: 0.5ms
│
├─ Input Handling (0.5-1ms)
│  ├─ Event polling: 0.3ms
│  └─ Action processing: 0.2-0.7ms
│
├─ Physics/Update (2-3ms)
│  ├─ Particle updates: 1ms
│  ├─ String vibration: 0.5ms
│  ├─ Animation: 0.5ms
│  └─ State cleanup: 0.5ms
│
├─ Rendering (8-10ms)
│  ├─ Background gradient: 2ms
│  ├─ Neck/strings: 2ms
│  ├─ Particles: 2ms
│  ├─ HUD/text: 1.5ms
│  ├─ Flip buffer: 0.5ms
│  └─ Overhead: 0.5ms
│
└─ Buffer/Margin (1-2ms)
```

### **Optimization Checklist**

```
BEFORE OPTIMIZATION:
□ Profile with cProfile (Python) or DevTools (JS)
□ Identify hotspot functions (>50% time)
□ Measure FPS with counter
□ Check memory usage (particles, cache)

AUDIO OPTIMIZATIONS:
□ Cache all generated notes (sound_cache dict)
□ Reuse pygame.mixer.Channels
□ Limit polyphony to 8
□ Use -16bit, 44100Hz standard

VISUAL OPTIMIZATIONS:
□ Limit particles to 50-100 max
□ Pre-calculate gradient (store as surface)
□ Batch string drawing (draw 6 at once, not loop)
□ Cache font renders
□ Use dirty rect updates (if applicable)

PHYSICS OPTIMIZATIONS:
□ Update vibrations only if alive
□ Remove dead vibrations immediately
□ Use simple math (sin/cos only where needed)
□ Avoid unnecessary allocations

MEMORY OPTIMIZATIONS:
□ Reuse particle objects via pooling
□ Limit sound cache to 50 notes
□ Clear old events from queue
□ Use __slots__ in classes
```

---

## 🧪 TESTING STRATEGY

### **Unit Test Cases**

```python
# Music Theory
def test_frequency_calculation():
    # String 6 (E, 82.41 Hz) at fret 5 should be A (110 Hz)
    assert calculate_frequency(5, 5) == 110.0 ± 0.1

# Geometry
def test_string_y_positions():
    # Should generate 6 strings with 40px spacing
    assert len(STRING_Y_POSITIONS) == 6
    assert all(STRING_Y_POSITIONS[i+1] - STRING_Y_POSITIONS[i] == 40)

# Audio
def test_sound_caching():
    # Playing same frequency twice should use cache
    freq = 110.0
    play_freq(freq)
    play_freq(freq)
    assert len(sound_cache) == 1

# Physics
def test_particle_gravity():
    p = Particle(100, 100)
    p.vy = 0
    p.update()
    assert p.vy == 0.1  # Gravity applied

# Input
def test_string_key_mapping():
    assert INPUT_MAP[pygame.K_a] == 0  # String 1
    assert INPUT_MAP[pygame.K_h] == 5  # String 6
```

### **Integration Tests**

```
□ Pluck string 1-6, verify sound plays
□ Change fret, verify pitch changes
□ Strum down then up, verify order
□ Play chord, verify 6 notes sound
□ Rapid clicking, verify no crashes (polyphony limit)
□ 60 seconds continuous play, check memory leak
```

### **Performance Tests**

```
□ Maintain 60 FPS with 50 particles
□ Audio latency <50ms (keypress to sound)
□ No audio clicks/pops on note transitions
□ Smooth animation with 8 simultaneous vibrations
□ Smooth gradient rendering (no stuttering)
```

### **User Acceptance Tests** (Musicians)

```
□ Chord shapes feel natural and familiar
□ Latency doesn't interfere with playing
□ Colors/lighting match professional studio vibe
□ Instructions are clear for absolute beginners
□ Enough chord variety for simple songs (4+ chords)
□ No frustrating UX quirks
```

---

## 🚨 ERROR HANDLING & DEBUGGING

### **Common Issues & Fixes**

| Issue | Cause | Debug | Fix |
|-------|-------|-------|-----|
| **No audio** | Mixer not initialized | Check `pygame.mixer.init()` called | Call with correct params: `(44100, -16, 2, 512)` |
| **Audio clips/distorts** | Volume too high | Check `MASTER_VOLUME`, channel volumes | Cap at 0.7, use `channel.set_volume()` |
| **Particles lag** | Too many active | `len(self.particles)` in debug | Cap `MAX_PARTICLES` at 50-100 |
| **Strings vibrate wrong** | Bad decay value | Print `amplitude` each frame | Use 0.95 (subtle) to 0.90 (obvious) |
| **Fret numbers wrong** | Off-by-one indexing | Print `(string_idx, fret_num)` | Verify array bounds 0-5 frets |
| **Strum sequence wrong** | Delay too short | Increase `STRUM_DELAY` | Test with 40-60ms range |
| **Colors look dull** | Gamma/display issue | Compare to reference image | Increase RGB values by +20-30 |
| **Mouse plucking misses** | Hitbox too small | Visualize hitbox: `draw_rect(screen, (255,0,0), hitbox)` | Increase radius to 15-20px |
| **Input lag** | Slow event loop | Profile with cProfile | Optimize hottest loops |
| **Memory leak** | Old objects not freed | Monitor memory over time | Implement object pooling |

### **Debug Flags**

```python
DEBUG_MODE = True  # Set to False for production

if DEBUG_MODE:
    # Draw hitboxes
    pygame.draw.circle(screen, (255, 0, 0), (mx, my), 15, 1)
    
    # Show FPS
    fps_text = font.render(f"FPS: {clock.get_fps():.1f}", True, (0, 255, 0))
    screen.blit(fps_text, (10, 10))
    
    # Show particle count
    particle_text = font.render(f"Particles: {len(self.particles)}", True, (0, 255, 0))
    screen.blit(particle_text, (10, 30))
    
    # Show active voices
    voice_text = font.render(f"Voices: {len(self.audio.active_channels)}/{MAX_POLYPHONY}", True, (0, 255, 0))
    screen.blit(voice_text, (10, 50))
```

---

## 📈 SCALING & RESPONSIVENESS

### **Adapting to Different Resolutions**

```python
# Calculate scale factor from reference (1400x800)
SCALE = SCREEN_WIDTH / 1400

# Apply to all dimensions
NECK_WIDTH_SCALED = NECK_WIDTH * SCALE
STRING_SPACING_SCALED = STRING_SPACING * SCALE
PARTICLE_SIZE_SCALED = int(3 * SCALE)

# Aspect ratio handling
if SCREEN_WIDTH / SCREEN_HEIGHT > 16/9:  # Wider than 16:9
    NECK_WIDTH *= (SCREEN_HEIGHT * 16/9) / SCREEN_WIDTH
```

### **Mobile Adaptation** (320-800px width)

```
On mobile, consider:
✓ Larger hit areas (20px instead of 15px)
✓ Vertical layout (neck takes full width)
✓ Touch gestures: swipe for strum, tap for pluck
✓ Single-string emphasis (less visual clutter)
✓ Portrait orientation support
✓ Hide control panel behind menu/tabs
```

---

## 📝 QUICK START CHECKLIST

```
PHASE 1: Core Structure (1-2 days)
□ Pygame/renderer initialized
□ Guitar neck drawn
□ 6 strings positioned
□ Keyboard input handling
□ Basic tone generation

PHASE 2: Interactivity (2-3 days)
□ String plucking works
□ Fret selection functional
□ Sound changes with fret
□ Strumming implemented
□ Particle effects on pluck

PHASE 3: Polish (3-4 days)
□ Ambient lighting
□ String vibration animation
□ HUD with fret/chord display
□ Control panel UI
□ Color scheme complete

PHASE 4: Optimization (1-2 days)
□ Profile and identify bottlenecks
□ Optimize rendering
□ Optimize audio
□ Test on target hardware
□ FPS stable at 60+

PHASE 5: Features (2-3 days)
□ Chord library (4+ chords)
□ Preset buttons
□ Effects (reverb, distortion)
□ Tutorial/help system
□ Settings menu

Total: 2-3 weeks for MVP, 4-6 weeks for full feature set
```

---

## 🎯 SUCCESS VERIFICATION

Run this checklist to confirm production-ready:

```
AUDIO:
□ All 6 strings produce distinct pitches
□ No audio clipping (volume spikes)
□ Harmonic content sounds "guitar-like"
□ <50ms latency keypress → sound
□ Max 8 simultaneous notes without cutoff

VISUAL:
□ 60 FPS maintained with particles active
□ Smooth string vibration decay
□ Ambient lights pulse subtly
□ Colors match professional studio aesthetic
□ Text readable on all backgrounds

GAMEPLAY:
□ Beginner can play chord in <2 minutes
□ All controls responsive
□ Mouse and keyboard both work
□ Strum timing feels natural
□ No crashes after 1 hour continuous play

PERFORMANCE:
□ Memory stable (no gradual increase)
□ CPU <30% utilization
□ GPU <50% utilization
□ Battery impact minimal (if mobile)
□ Smooth on reference hardware
```

---

**Document Version**: Technical Specs v1.5
**Last Updated**: 2026
**Status**: Production-Ready Reference
