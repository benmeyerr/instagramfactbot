from pathlib import Path

BASE_DIR = Path(__file__).parent

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30
VIDEO_DURATION = 60

BACKGROUND_DIR = BASE_DIR / "backgrounds"
MUSIC_DIR = BASE_DIR / "music"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
FACTS_FILE = BASE_DIR / "facts.json"

FONT_PATH = "C:\\Windows\\Fonts\\arialbd.ttf"
FONT_SIZE = 70
FONT_COLOR = (255, 255, 255, 255)
OUTLINE_COLOR = (0, 0, 0, 255)
OUTLINE_WIDTH = 4

TEXT_FADE_DURATION = 0.5
PADDING_BETWEEN_FACTS = 1.0

TTS_ENGINE = "gtts"
MUSIC_VOLUME = 0.15

TEXT_MARGIN = 80


def ensure_dirs():
    for d in [BACKGROUND_DIR, MUSIC_DIR, OUTPUT_DIR, TEMP_DIR]:
        d.mkdir(parents=True, exist_ok=True)
