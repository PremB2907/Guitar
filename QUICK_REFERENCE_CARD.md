# 🎸 E-GUITAR STUDIO: QUICK REFERENCE CARD

**Print this page. Keep it at your desk. Bookmark it. You'll use it constantly.**

---

## ⚡ ESSENTIAL CONSTANTS AT A GLANCE

```
SCREEN:           1400 × 800 px | 60 FPS | 16:9 aspect
GUITAR NECK:      X=200, Y=250 | W=800, H=300
STRINGS (6):      Y spacing: 40px | X span: 250-950px
FRETS (6):        X spacing: 110px between centers
AUDIO:            44100 Hz, 16-bit, 2ch, max 8 voices
FPS:              60 (16.67ms budget)
PARTICLES:        Max 50-100 | Decay 0.02/frame | Gravity 0.1
```

---

## 🎵 STRING FREQUENCIES (Hz)

```
┌─────────────────────────────────────┐
│ STRING │ NOTE │  FREQ (Hz)  │ COLOR │
├─────────────────────────────────────┤
│   1    │  E   │   329.63    │  RED  │
│   2    │  B   │   246.94    │ ORANGE│
│   3    │  G   │   196.00    │YELLOW │
│   4    │  D   │   146.83    │ GREEN │
│   5    │  A   │   110.00    │ BLUE  │
│   6    │  E   │    82.41    │PURPLE │
└─────────────────────────────────────┘
```

---

## 📐 KEYBOARD MAPPING

```
STRINGS:              FRETS:            CHORDS:
A = String 1 (E)     1 = Fret 0 (open) Q = C Major
S = String 2 (B)     2 = Fret 1        W = G Major
D = String 3 (G)     3 = Fret 2        E = A Minor
F = String 4 (D)     4 = Fret 3        R = F Major
G = String 5 (A)     5 = Fret 4
H = String 6 (E)     6 = Fret 5        STRUM:
                                       ↑ = Up
MOUSE: Click strings to pluck           ↓ = Down
ESC: Quit
```

---

## 🎼 BEGINNER CHORDS (Finger Positions)

```
CHORD: Am (A Minor) - EASIEST
┌─ String ─┐
│ E: 0 (X) │
│ B: 0 (X) │
│ G: 2 (1) │
│ D: 2 (1) │
│ A: 1 (1) │
│ E: 0 (X) │
└──────────┘

CHORD: Em (E Minor) - EASIEST #2
┌─ String ─┐
│ E: 0 (X) │
│ B: 2 (1) │
│ G: 2 (1) │
│ D: 0 (X) │
│ A: 0 (X) │
│ E: 0 (X) │
└──────────┘

CHORD: C (C Major) - EASY
┌─ String ─┐
│ E: 0 (X) │
│ B: 3 (3) │
│ G: 2 (2) │
│ D: 0 (X) │
│ A: 1 (1) │
│ E: 0 (X) │
└──────────┘

CHORD: G (G Major) - EASY
┌─ String ─┐
│ E: 3 (1) │
│ B: 2 (1) │
│ G: 0 (X) │
│ D: 0 (X) │
│ A: 0 (X) │
│ E: 3 (1) │
└──────────┘

Legend:
0 = Open string (don't fret)
X = Muted (don't play)
N = Fret number (numbers in parentheses = finger pressure)
```

---

## 📊 FREQUENCY FORMULA

```
FORMULA:  F(string, fret) = Base_Freq × 2^(fret / 12)

EXAMPLES:
String 6 (Low E, 82.41 Hz)
  at Fret 0: 82.41 × 1.000 = 82.41 Hz (E)
  at Fret 1: 82.41 × 1.059 = 87.31 Hz (F)
  at Fret 5: 82.41 × 1.335 = 110.0 Hz (A)
  at Fret 12: 82.41 × 2.000 = 164.8 Hz (E octave up)

String 1 (High E, 329.63 Hz)
  at Fret 0: 329.63 × 1.000 = 329.63 Hz (E)
  at Fret 3: 329.63 × 1.189 = 392.0 Hz (G)
  at Fret 5: 329.63 × 1.335 = 440.0 Hz (A)
  at Fret 7: 329.63 × 1.498 = 494.0 Hz (B)

QUICK TABLE (12 Semitone Multipliers):
0:1.000  1:1.059  2:1.122  3:1.189  4:1.260  5:1.335
6:1.414  7:1.498  8:1.587  9:1.682  10:1.782 11:1.888 12:2.000
```

---

## 🎨 COLOR CODES (RGB HEX)

```
ENVIRONMENT:
#0A0E1F = Navy bg        #1A1A2E = Charcoal        #000000 = Black

NEON ACCENTS:
#00D9FF = Cyan (HUD)     #00FF00 = Lime (Waveform) #FF1493 = Hot Pink

WOOD/METAL:
#3D2817 = Dark Wood      #C0C0C0 = Silver (Frets)

STRING COLORS (RGB):
String 1: (220, 100, 100) red
String 2: (255, 140, 50)  orange
String 3: (255, 200, 50)  yellow
String 4: (100, 200, 100) green
String 5: (100, 150, 255) blue
String 6: (150, 100, 200) purple
```

---

## ⚙️ TUNING & DECAY CONSTANTS

```
VIBRATION DECAY:     0.95 per frame (subtle) to 0.90 (obvious)
GLOW DECAY:          2.0 per frame (0-100 scale)
PARTICLE DECAY:      0.02 per frame
AMPLITUDE:           20 pixels (vibration)
STRUM DELAY:         40 ms between strings
AUDIO DURATION:      2.0 seconds (with decay envelope)
ENVELOPE CURVE:      exp(-2.5 × t)

OPTIMAL SETTINGS (tested):
Vibration Amplitude: 18-22 px
Vibration Frequency: 0.25-0.35 cycles/frame
Particle Gravity:    0.08-0.12 acceleration
Glow Intensity:      100 at pluck, decays to 0
```

---

## 🔧 PYGAME BOILERPLATE

```python
# INIT
import pygame
pygame.init()
pygame.mixer.init(44100, -16, 2, 512)
screen = pygame.display.set_mode((1400, 800))
clock = pygame.time.Clock()

# MAIN LOOP
while running:
    delta = (pygame.time.get_ticks() - last_time) / 1000.0
    last_time = pygame.time.get_ticks()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            # Handle key
            pass
    
    # Update
    # Render
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
```

---

## 🎙️ AUDIO SYNTHESIS SNIPPET

```python
def generate_note(freq, duration=2.0):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)
    
    # Multi-harmonic (realistic guitar tone)
    wave = (np.sin(2*np.pi*freq*t) * 0.6 +
            np.sin(4*np.pi*freq*t) * 0.3 +
            np.sin(6*np.pi*freq*t) * 0.1)
    
    # Envelope (realistic decay)
    envelope = np.exp(-2.5 * t)
    wave *= envelope
    wave /= np.max(np.abs(wave))
    
    # Convert to audio
    mono = (wave * 32767).astype(np.int16)
    stereo = np.column_stack((mono, mono))
    return pygame.sndarray.make_sound(stereo)
```

---

## 📐 COORDINATE CALCULATIONS

```
STRING POSITIONS (Y-axis):
String 1: NECK_Y + 40 + (0 × 40) = 290
String 2: NECK_Y + 40 + (1 × 40) = 330
String 3: NECK_Y + 40 + (2 × 40) = 370
String 4: NECK_Y + 40 + (3 × 40) = 410
String 5: NECK_Y + 40 + (4 × 40) = 450
String 6: NECK_Y + 40 + (5 × 40) = 490

FRET POSITIONS (X-axis):
Fret 0 (Nut):   NECK_X + 50 = 250
Fret 1:         NECK_X + 160 = 360
Fret 2:         NECK_X + 270 = 470
Fret 3:         NECK_X + 380 = 580  ← DOT INLAY
Fret 4:         NECK_X + 490 = 690
Fret 5:         NECK_X + 600 = 800  ← DOT INLAY

HUD (Top-left):
X=50, Y=50, W=350, H=150

CONTROL PANEL (Right side):
X=1050, Y=100, W=300, H=600
```

---

## ⏱️ TIMING REFERENCE

```
FRAME BUDGET (60 FPS = 16.67ms per frame):
  Audio processing:  3-4ms
  Input handling:    0.5-1ms
  Physics/updates:   2-3ms
  Rendering:         8-10ms
  ─────────────────────────
  Total:             ~16.67ms (with margin)

AUDIO LATENCY TARGET: <50ms (keypress to sound)

STRUM TIMING:
  40ms delay × 6 strings = 240ms per full strum
  = 4 strums per second (tempo-appropriate)
  
  At 120 BPM: 1 beat = 500ms
  Strum is faster than individual beat (natural)
```

---

## ✅ DEBUGGING QUICK COMMANDS

```python
# FPS Counter
fps = clock.get_fps()
fps_text = font.render(f"FPS: {fps:.1f}", True, (0,255,0))
screen.blit(fps_text, (10,10))

# Particle Count
particle_text = font.render(f"P: {len(particles)}", True, (0,255,0))
screen.blit(particle_text, (10,30))

# Voice Count
voice_text = font.render(f"V: {len(active_sounds)}/8", True, (0,255,0))
screen.blit(voice_text, (10,50))

# Mouse Position
mx, my = pygame.mouse.get_pos()
print(f"Mouse: ({mx}, {my})")

# Audio Latency Check (rough)
import time
start = time.time()
play_freq(440)
elapsed = (time.time() - start) * 1000
print(f"Latency: {elapsed:.1f}ms")

# Hitbox Visualization
pygame.draw.circle(screen, (255,0,0), (mx,my), 15, 1)
```

---

## 🎯 COMMON OPERATIONS

```
PLUCK A STRING:
frequency = STRINGS[string_idx][1] * (2 ** (fret / 12))
play_freq(frequency, volume=0.8)

PLAY A CHORD:
for i, fret in enumerate(CHORDS["Am"]):
    if fret is not None and fret != 0:
        freq = STRINGS[i][1] * (2 ** (fret / 12))
        play_freq(freq, volume=0.6)

EMIT PARTICLES:
for _ in range(8):
    if len(particles) < 50:
        particles.append(Particle(x, y))

UPDATE VIBRATION:
for string_id in list(vibrations.keys()):
    vibrations[string_id].update()
    if vibrations[string_id].amplitude < 0.1:
        del vibrations[string_id]

DRAW STRING WITH VIBRATION:
for i, string_y in enumerate(STRING_Y_POSITIONS):
    vibration_offset = vibrations.get(i, None)
    if vibration_offset:
        offset = vibration_offset.get_offset(STRING_X1)
    else:
        offset = 0
    
    pygame.draw.line(screen, STRING_COLORS[i],
                     (STRING_X1, string_y + offset),
                     (STRING_X2, string_y + offset), 2)
```

---

## 📋 TESTING CHECKLIST

```
AUDIO TEST:
□ String 1 plays 329.63 Hz
□ String 6 plays 82.41 Hz
□ Fret 5 of string 6 = 110 Hz (A)
□ Fret 12 doubles frequency
□ No clicks between notes
□ Max 8 simultaneous notes

VISUAL TEST:
□ 60 FPS with 50 particles
□ Strings visible and spaced correctly
□ Colors match reference (no color drift)
□ Frets at correct positions
□ Glow fades smoothly

GAMEPLAY TEST:
□ A-H keys pluck strings
□ 1-6 keys change frets
□ ↑↓ keys strum
□ Q/W/E/R play chords
□ Mouse clicks work
□ All chords sound harmonic
□ No lag between keypress and sound
```

---

## 🚨 TROUBLESHOOTING MAP

```
PROBLEM → CHECK → FIX
─────────────────────────────────────────────────────
No sound → mixer init → pygame.mixer.init(44100,-16,2,512)
         → volume      → MASTER_VOLUME = 0.7
         → channels    → channel.set_volume(0.7)

Audio clip → MASTER_VOLUME too high → Set to 0.6-0.7
          → Individual volume too high → Cap at 1.0

Lag    → FPS dropping → profile with cProfile
      → Particle max → reduce MAX_PARTICLES
      → Audio latency → use channel pool

Wrong  → Frequency formula → check fret_calc
pitch  → String tuning → verify STRINGS array
       → Fret math → 2^(fret/12), not 2*(fret/12)

Frozen → Dead loop → add prints to debug
       → Blocking call → use async/threading
       → Out of memory → add cleanup code
```

---

## 📚 REFERENCE LINKS (PYTHON)

```
NumPy Audio:  https://numpy.org/
Pygame Audio: https://www.pygame.org/docs/ref/mixer.html
Music Math:  https://en.wikipedia.org/wiki/Equal_temperament
Guitar Tones: https://en.wikipedia.org/wiki/Electric_guitar
```

---

## 🎯 FINAL REMINDERS

```
1. Test on target hardware early
2. Profile before optimizing
3. Cache audio (don't regenerate same freq)
4. Clean up finished audio channels
5. Limit particles to 50-100 max
6. Use 44100 Hz sample rate (standard)
7. Check polyphony limit (8 max)
8. Use channel.set_volume(), not sound.set_volume()
9. Keep strings properly spaced (40px)
10. Don't forget to pygame.quit()
```

---

**Laminate this page. Keep it next to your monitor. Reference it constantly.**

**Version:** Quick Ref v1.0 | **Status:** Production-Ready
