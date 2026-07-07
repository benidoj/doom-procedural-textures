"""
sounds.py  –  Audio für den Doom-Klon.

Priorität:
  1. Echte Sounddatei aus assets/ (ogg / wav / mp3)
  2. Eingebauter Synthesizer als Fallback

Musik läuft über pygame.mixer.music (echter Loop, geringerer RAM).
Effekte laufen über pygame.mixer.Sound.
"""
import math
import array
import os
import pygame

# ── Globale Handles ────────────────────────────────────────────────────────
PLAYER_HURT_SOUND  = None
ENEMY_HURT_SOUND   = None
PICKUP_SOUND       = None
WEAPON_SOUNDS      = {}
BOSS_HURT_SOUND    = None
BOSS_ROAR_SOUND    = None

_INITIALIZED = False
_CURRENT_MUSIC_PATH = None   # für pygame.mixer.music
_CURRENT_MUSIC_SOUND = None

# Assets-Ordner liegt neben dieser Datei
_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


# ── Audio-Init ─────────────────────────────────────────────────────────────
def _init_audio():
    global _INITIALIZED
    if _INITIALIZED:
        return True
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, 2048)   # Stereo für Musik
        _INITIALIZED = True
        return True
    except Exception:
        return False


# ── Datei-Loader ───────────────────────────────────────────────────────────
def _asset(filename):
    """Vollpfad zu einer Asset-Datei (prüft nicht ob vorhanden)."""
    return os.path.join(_ASSETS, filename)


def _load_sfx(name):
    """
    Versucht name.ogg, name.wav in assets/ zu laden.
    Gibt pygame.mixer.Sound oder None zurück.
    """
    if not _init_audio():
        return None
    for ext in ("ogg", "wav"):
        p = _asset(f"{name}.{ext}")
        if os.path.isfile(p):
            try:
                return pygame.mixer.Sound(p)
            except Exception:
                pass
    return None


def _music_path(name):
    """Gibt den ersten gefundenen Musik-Pfad zurück oder None."""
    for ext in ("ogg", "mp3", "wav"):
        p = _asset(f"{name}.{ext}")
        if os.path.isfile(p):
            return p
    return None


# ── Primitive Wellenformen ─────────────────────────────────────────────────
def _sine(t, freq):
    return math.sin(2 * math.pi * freq * t)

def _saw(t, freq):
    return 2.0 * ((t * freq) % 1.0) - 1.0

def _square(t, freq, duty=0.5):
    return 1.0 if (t * freq) % 1.0 < duty else -1.0

def _tri(t, freq):
    phase = (t * freq) % 1.0
    return 4.0 * abs(phase - 0.5) - 1.0

def _soft_clip(v):
    return math.tanh(v * 1.35) / math.tanh(1.35)

def _note(base_freq, semitone):
    return base_freq * (2.0 ** (semitone / 12.0))

def _noise(seed, i):
    n = (i * 1619 + seed * 6971) & 0x7FFFFFFF
    n = (n >> 13) ^ n
    n = ((n * (n * n * 60493 + 19990303) + 1376312589) & 0x7FFFFFFF)
    return ((n & 0xFFFF) / 32767.5) - 1.0


# ── Synthesizer-Kern ───────────────────────────────────────────────────────
def _build(gen_fn, duration_ms, volume=0.4, sample_rate=44100):
    """gen_fn(t, i, n) → float[-1,1]. Gibt pygame.mixer.Sound zurück."""
    if not _init_audio():
        return None
    n = int(sample_rate * duration_ms / 1000.0)
    mixer_info = pygame.mixer.get_init()
    channels = mixer_info[2] if mixer_info else 1
    buf = array.array('h', [0] * n * channels)
    for i in range(n):
        t = i / sample_rate
        sample = gen_fn(t, i, n)
        if isinstance(sample, tuple):
            left = sample[0] * volume
            right = sample[1] * volume
        else:
            left = right = sample * volume
        left = max(-1.0, min(1.0, _soft_clip(left)))
        right = max(-1.0, min(1.0, _soft_clip(right)))
        if channels == 1:
            buf[i] = int(((left + right) * 0.5) * 32767)
        else:
            base = i * channels
            buf[base] = int(left * 32767)
            buf[base + 1] = int(right * 32767)
            for ch in range(2, channels):
                buf[base + ch] = int(((left + right) * 0.5) * 32767)
    try:
        return pygame.mixer.Sound(buffer=buf.tobytes())
    except Exception:
        return None

# Öffentlich (für enemies.py-Kompatibilität)
def _make_tone(freq, duration_ms, volume=0.4, sample_rate=44100):
    def gen(t, i, n):
        env = min(1.0, (n - i) / max(1, sample_rate * 0.02))
        return _sine(t, freq) * env
    return _build(gen, duration_ms, volume, sample_rate)


# ── Synthesizer-Sounds (Fallback) ──────────────────────────────────────────
def _synth_pistol():
    def gen(t, i, n):
        snap = _noise(7, i) * math.exp(-t * 115.0) * 0.85
        body = (_sine(t, 180 + 520 * math.exp(-t * 35.0))
                + 0.35 * _square(t, 720, 0.42)) * math.exp(-t * 24.0)
        slide = _tri(t, 1700) * math.exp(-max(0.0, t - 0.055) * 80.0) * 0.16
        return snap + body * 0.55 + slide
    return _build(gen, 145, volume=0.68)

def _synth_shotgun():
    def gen(t, i, n):
        blast = _noise(13, i) * math.exp(-t * 10.5) * 0.72
        crack = _noise(3, i * 5) * math.exp(-t * 62.0) * 0.65
        boom = (_sine(t, 54) + 0.45 * _sine(t, 92)) * math.exp(-t * 8.0)
        pump = 0.0
        if t > 0.17:
            pump_t = t - 0.17
            pump = (_noise(31, i) * 0.35 + _square(pump_t, 900, 0.22) * 0.2) * math.exp(-pump_t * 38.0)
        return blast + crack + boom * 0.62 + pump
    return _build(gen, 360, volume=0.76)

def _synth_rifle():
    def gen(t, i, n):
        crack = _noise(42, i) * math.exp(-t * 95.0) * 0.75
        body = (_square(t, 310, 0.38) + 0.35 * _sine(t, 930)) * math.exp(-t * 32.0)
        mech = _tri(t, 2400) * math.exp(-max(0.0, t - 0.035) * 100.0) * 0.11
        return crack + body * 0.48 + mech
    return _build(gen, 120, volume=0.62)

def _synth_plasma():
    def gen(t, i, n):
        env = math.exp(-t * 13.0)
        sweep = 2200 - 1500 * min(1.0, t / 0.16)
        zap = (_sine(t, sweep) + 0.38 * _sine(t, sweep * 1.51)) * env
        fizz = (_noise(99, i) * 0.28 + _square(t, 3600, 0.28) * 0.12) * math.exp(-t * 24.0)
        wobble = 0.08 * math.sin(t * 55.0)
        left = zap * (0.62 + wobble) + fizz
        right = zap * (0.62 - wobble) + fizz * 0.85
        return left, right
    return _build(gen, 170, volume=0.56)

def _synth_rocket():
    def gen(t, i, n):
        ignition = _noise(5, i) * math.exp(-t * 52.0) * 0.55
        whoosh = _noise(19, i // 2) * math.exp(-t * 4.2) * 0.42
        motor = (_saw(t, 84 + 24 * math.sin(t * 20.0))
                 + 0.35 * _sine(t, 168)) * math.exp(-t * 5.0)
        boom = (_sine(t, 48) + 0.65 * _sine(t, 31)) * math.exp(-t * 6.3)
        left = ignition + whoosh + motor * 0.28 + boom * 0.58
        right = ignition * 0.9 + whoosh * 1.08 + motor * 0.34 + boom * 0.58
        return left, right
    return _build(gen, 430, volume=0.78)

def _synth_player_hurt():
    def gen(t, i, n):
        env  = math.exp(-t * 18.0)
        grunt= _sine(t, 150 + _noise(1, i) * 25) * 0.6
        air  = _noise(55, i) * math.exp(-t * 30.0) * 0.3
        return (grunt + air) * env
    return _build(gen, 160, volume=0.45)

def _synth_enemy_hurt():
    def gen(t, i, n):
        env = math.exp(-t * 22.0)
        return (_sine(t, 300) + 0.4 * _noise(77, i)) * env
    return _build(gen, 100, volume=0.40)

def _synth_pickup():
    notes = [440, 550, 660, 880]
    seg   = 60   # ms pro Note
    def gen(t, i, n):
        ni  = min(int(t / (seg / 1000.0)), len(notes) - 1)
        env = 1.0 - t / (len(notes) * seg / 1000.0)
        return _sine(t, notes[ni]) * max(0.0, env)
    return _build(gen, len(notes) * seg, volume=0.48)

def _synth_boss_hurt():
    def gen(t, i, n):
        env  = math.exp(-t * 7.0)
        low  = (_sine(t, 70) + 0.5 * _saw(t, 55)) * 0.55
        mid  = _noise(77, i) * 0.35
        return (low + mid) * env
    return _build(gen, 270, volume=0.58)

def _synth_boss_roar():
    def gen(t, i, n):
        env    = min(1.0, t * 4.0) * math.exp(-t * 2.2)
        grunt  = (_saw(t, 50 + _noise(33, i) * 6) * 0.5
                 + _square(t, 70, 0.4) * 0.2)
        rumble = _noise(11, i) * math.exp(-t * 3.5) * 0.28
        return (grunt + rumble) * env
    return _build(gen, 750, volume=0.68)


# ── Level-Musiksynthese (Fallback) ────────────────────────────────────────
def _infer_music_world(level_index: int):
    if 10 <= level_index <= 13:
        return "space"
    if 14 <= level_index <= 17:
        return "ice"
    if 18 <= level_index <= 21:
        return "cyber"
    return "hell"


def _synth_level_music(level_index: int, world=None, is_boss=False):
    world = (world or _infer_music_world(level_index)).lower()
    is_boss = is_boss or level_index in {9, 13, 17, 21}

    profiles = {
        "hell": {
            "bpm": 116, "base": 55.0, "beats": 32,
            "bass": [0, 0, 3, 0, 0, 6, 5, 3],
            "arp": [12, 15, 12, 10, 12, 17, 15, 10],
            "chords": [[0, 3, 7], [0, 5, 8], [-2, 3, 7], [0, 6, 10]],
            "hat": 0.035, "glitch": 0.0,
        },
        "space": {
            "bpm": 104, "base": 65.41, "beats": 32,
            "bass": [0, 0, 7, 5, 0, 3, 7, 10],
            "arp": [12, 19, 15, 22, 12, 17, 15, 19],
            "chords": [[0, 7, 12], [3, 10, 15], [5, 12, 17], [2, 9, 14]],
            "hat": 0.025, "glitch": 0.02,
        },
        "ice": {
            "bpm": 96, "base": 73.42, "beats": 32,
            "bass": [0, 0, 5, 0, 7, 5, 3, 0],
            "arp": [12, 19, 24, 19, 15, 22, 27, 22],
            "chords": [[0, 5, 12], [2, 7, 14], [3, 10, 15], [0, 7, 12]],
            "hat": 0.018, "glitch": 0.0,
        },
        "cyber": {
            "bpm": 132, "base": 61.74, "beats": 32,
            "bass": [0, 0, 6, 0, 10, 0, 6, 3],
            "arp": [12, 18, 24, 13, 22, 18, 25, 16],
            "chords": [[0, 6, 10], [1, 7, 13], [0, 10, 15], [-1, 6, 12]],
            "hat": 0.045, "glitch": 0.065,
        },
    }

    profile = profiles.get(world, profiles["hell"])
    if is_boss:
        profile = {
            "bpm": 126, "base": 49.0, "beats": 32,
            "bass": [0, 0, 1, 0, 6, 0, 5, 1],
            "arp": [12, 13, 18, 12, 10, 13, 18, 22],
            "chords": [[0, 1, 6], [0, 6, 10], [-1, 5, 11], [0, 3, 9]],
            "hat": 0.055, "glitch": 0.04,
        }

    bpm = profile["bpm"]
    beat_sec = 60.0 / bpm
    beats = profile["beats"]
    duration_ms = int(beats * beat_sec * 1000)
    base = profile["base"] * (2.0 ** ((level_index % 3 - 1) / 24.0))
    bass_pattern = profile["bass"]
    arp_pattern = profile["arp"]
    chords = profile["chords"]
    hat_vol = profile["hat"]
    glitch_vol = profile["glitch"]

    def gen(t, i, n):
        beat = t / beat_sec
        beat_i = int(beat)
        beat_pos = beat - beat_i
        step = int(beat * 4)
        step_pos = (beat * 4.0) - step

        bass_note = bass_pattern[int(beat * 2) % len(bass_pattern)]
        bass_pos = (beat * 2.0) % 1.0
        bass_env = min(1.0, bass_pos * 12.0) * math.exp(-bass_pos * (4.2 if is_boss else 3.4))
        bass_freq = _note(base, bass_note)
        bass = (_saw(t, bass_freq) * 0.13 + _square(t, bass_freq * 0.5, 0.42) * 0.09) * bass_env

        chord = chords[(beat_i // 4) % len(chords)]
        pad_amp = 0.026 if not is_boss else 0.018
        pad_l = pad_r = 0.0
        for ci, semi in enumerate(chord):
            f = _note(base * 2.0, semi)
            slow = 0.65 + 0.35 * math.sin(t * (0.35 + ci * 0.11))
            pad_l += _sine(t, f * (1.0 + ci * 0.002)) * pad_amp * slow
            pad_r += _sine(t, f * (0.998 - ci * 0.001)) * pad_amp * slow

        arp_note = arp_pattern[step % len(arp_pattern)]
        arp_freq = _note(base * 2.0, arp_note)
        arp_env = min(1.0, step_pos * 14.0) * math.exp(-step_pos * (7.0 if world != "ice" else 5.0))
        arp_wave = (_tri(t, arp_freq) * 0.055 + _sine(t, arp_freq * 2.0) * 0.018) * arp_env
        pan = math.sin(step * 0.65) * 0.28

        kick = 0.0
        if beat_i % 2 == 0 or is_boss:
            kick = _sine(t, 46 + 72 * math.exp(-beat_pos * 18.0)) * math.exp(-beat_pos * 10.0) * (0.16 if is_boss else 0.11)

        snare = 0.0
        if beat_i % 4 == 2:
            snare = _noise(71, i) * math.exp(-beat_pos * 18.0) * (0.075 if is_boss else 0.055)

        hat = 0.0
        if step % 2 == 0 or world == "cyber":
            hat = _noise(83, i * 3) * math.exp(-step_pos * 34.0) * hat_vol

        glitch = 0.0
        if glitch_vol and step % 7 == 0:
            glitch = (_square(t, 1600 + 90 * (step % 5), 0.18)
                      + _noise(121 + step, i)) * math.exp(-step_pos * 28.0) * glitch_vol

        left = bass + pad_l + arp_wave * (0.72 - pan) + kick + snare + hat + glitch
        right = bass + pad_r + arp_wave * (0.72 + pan) + kick + snare * 0.9 + hat * 0.82 - glitch * 0.4
        return left, right

    return _build(gen, duration_ms, volume=0.95)


# ── Lazy-Init ──────────────────────────────────────────────────────────────
def _ensure_sounds():
    global PLAYER_HURT_SOUND, ENEMY_HURT_SOUND, PICKUP_SOUND
    global WEAPON_SOUNDS, BOSS_HURT_SOUND, BOSS_ROAR_SOUND

    if PLAYER_HURT_SOUND is None:
        PLAYER_HURT_SOUND = _load_sfx("player_hurt") or _synth_player_hurt()
    if ENEMY_HURT_SOUND is None:
        ENEMY_HURT_SOUND  = _load_sfx("enemy_hurt")  or _synth_enemy_hurt()
    if PICKUP_SOUND is None:
        PICKUP_SOUND      = _load_sfx("pickup")       or _synth_pickup()
    if BOSS_HURT_SOUND is None:
        BOSS_HURT_SOUND   = _load_sfx("boss_hurt")    or _synth_boss_hurt()
    if BOSS_ROAR_SOUND is None:
        BOSS_ROAR_SOUND   = _load_sfx("boss_roar")    or _synth_boss_roar()

    if not WEAPON_SOUNDS:
        WEAPON_SOUNDS = {
            'pistol':            _load_sfx("pistol")  or _synth_pistol(),
            'shotgun':           _load_sfx("shotgun") or _synth_shotgun(),
            'rifle':             _load_sfx("rifle")   or _synth_rifle(),
            'plasma rifle':      _load_sfx("plasma")  or _synth_plasma(),
            'rocket launcher':   _load_sfx("rocket")  or _synth_rocket(),
        }


# ── Öffentliche API ────────────────────────────────────────────────────────
def play_level_music(level_index: int, world=None, is_boss=False):
    global _CURRENT_MUSIC_PATH, _CURRENT_MUSIC_SOUND
    if not _init_audio():
        return

    world = (world or _infer_music_world(level_index)).lower()
    is_boss = is_boss or level_index in {9, 13, 17, 21}
    names = []
    if is_boss:
        names.extend((f"music_boss_{world}", "music_boss"))
    else:
        names.extend((f"music_{world}", f"music_level{level_index}"))
    path = None
    for name in names:
        path = _music_path(name)
        if path:
            break

    if path:
        # Echte Datei → pygame.mixer.music (echter Stream, kein RAM-Problem)
        try:
            pygame.mixer.music.stop()
            _CURRENT_MUSIC_SOUND = None
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(0.50)
            pygame.mixer.music.play(-1)
            _CURRENT_MUSIC_PATH = path
            return
        except Exception:
            pass

    # Fallback: synthetischer Loop via Sound
    try:
        pygame.mixer.stop()
        pygame.mixer.music.stop()
    except Exception:
        pass
    snd = _synth_level_music(level_index, world, is_boss)
    _CURRENT_MUSIC_SOUND = snd
    if snd:
        try:
            snd.play(-1)
        except Exception:
            pass


def stop_music():
    global _CURRENT_MUSIC_SOUND
    if not _init_audio():
        return
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    try:
        pygame.mixer.stop()
    except Exception:
        pass
    _CURRENT_MUSIC_SOUND = None


def play_weapon_fire(weapon_name: str = "pistol"):
    _ensure_sounds()
    snd = WEAPON_SOUNDS.get(weapon_name.lower()) or WEAPON_SOUNDS.get('pistol')
    if snd:
        try:
            snd.play()
        except Exception:
            pass


def play_enemy_hurt(is_boss=False):
    _ensure_sounds()
    snd = BOSS_HURT_SOUND if is_boss else ENEMY_HURT_SOUND
    if snd:
        try:
            snd.play()
        except Exception:
            pass


def play_player_hurt():
    _ensure_sounds()
    if PLAYER_HURT_SOUND:
        try:
            PLAYER_HURT_SOUND.play()
        except Exception:
            pass


def play_pickup():
    _ensure_sounds()
    if PICKUP_SOUND:
        try:
            PICKUP_SOUND.play()
        except Exception:
            pass


def play_boss_roar():
    _ensure_sounds()
    if BOSS_ROAR_SOUND:
        try:
            BOSS_ROAR_SOUND.play()
        except Exception:
            pass
