COLS       = 10
ROWS       = 20
CELL       = 34
PANEL_W    = 200
WIDTH      = COLS * CELL + PANEL_W
HEIGHT     = ROWS * CELL
FPS        = 60

FALL_SPEED_BASE = 700
FALL_SPEED_MIN  = 80
LINES_PER_LEVEL = 10
MAX_LEVEL       = 15

SCORE_TABLE = {1: 100, 2: 300, 3: 500, 4: 800}

BG              = (8,    6,   14)
GRID_LINE       = (28,   22,  45)
PANEL_BG        = (12,   9,   22)
PANEL_BORDER    = (60,   0,  100)

COL_WHITE       = (220, 210, 240)
COL_GRAY        = (90,   80, 120)
COL_ACCENT      = (180,   0, 220)
COL_ACCENT2     = (220,   0,  80)
COL_GOLD        = (200, 160,   0)
COL_GREEN       = (0,   200,  80)

OVERLAY_COLOR   = (5,    3,   12, 200)

PIECE_COLORS = {
    'I': (0,   190, 210),
    'O': (200, 160,   0),
    'T': (160,   0, 200),
    'S': (0,   180,  70),
    'Z': (200,  20,  50),
    'J': (20,   60, 200),
    'L': (200, 100,   0),
}

SHAPES = {
    'I': [[1, 1, 1, 1]],
    'O': [[1, 1], [1, 1]],
    'T': [[0, 1, 0], [1, 1, 1]],
    'S': [[0, 1, 1], [1, 1, 0]],
    'Z': [[1, 1, 0], [0, 1, 1]],
    'J': [[1, 0, 0], [1, 1, 1]],
    'L': [[0, 0, 1], [1, 1, 1]],
}

PARTICLE_COUNT      = 18
PARTICLE_LIFETIME   = 55
PARTICLE_SPEED_MAX  = 5.5
PARTICLE_SIZE_MAX   = 5

import os
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR      = os.path.join(BASE_DIR, "assets")
MUSIC_DIR       = os.path.join(ASSETS_DIR, "music")
SOUNDS_DIR      = os.path.join(ASSETS_DIR, "sounds")
FONTS_DIR       = os.path.join(ASSETS_DIR, "fonts")
DATA_DIR        = os.path.join(BASE_DIR, "data")
RECORDS_LOCAL   = os.path.join(DATA_DIR, "local_records.json")
FIREBASE_CREDS  = os.path.join(DATA_DIR, "firebase_credentials.json")

MUSIC_LEVEL_MAP = {
    1:  "level_1",
    3:  "level_2",
    5:  "level_3",
    7:  "level_4",
    9:  "level_5",
    11: "level_6",
    13: "level_7",
}
MUSIC_EXTENSIONS = [".mp3", ".ogg", ".wav"]
MUSIC_VOLUME     = 0.5
MUSIC_FADE_MS    = 1500

FIREBASE_COLLECTION = "records"
TOP_RECORDS_LIMIT   = 10

DEFAULT_LANG = "en"
AVAILABLE_LANGS = ["es", "en", "de", "fr", "ru"]
