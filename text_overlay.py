import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, vfx

from config import (
    VIDEO_WIDTH, VIDEO_HEIGHT, FONT_PATH, FONT_SIZE,
    FONT_COLOR, OUTLINE_COLOR, OUTLINE_WIDTH, TEXT_MARGIN,
    TEXT_FADE_DURATION,
)


def _load_font(size=None):
    size = size or FONT_SIZE
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except (OSError, IOError):
        try:
            return ImageFont.truetype("arial.ttf", size)
        except (OSError, IOError):
            return ImageFont.load_default()


def wrap_text(text, font, max_width):
    words = text.split()
    lines = []
    current_line = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = font.getbbox(test_line)
        line_width = bbox[2] - bbox[0]
        if line_width <= max_width and current_line:
            current_line.append(word)
        elif not current_line:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    return "\n".join(lines)


def render_text_image(text):
    font = _load_font()
    max_width = VIDEO_WIDTH - TEXT_MARGIN * 2
    wrapped = wrap_text(text, font, max_width)

    dummy_img = Image.new("RGBA", (1, 1))
    dummy_draw = ImageDraw.Draw(dummy_img)
    bbox = dummy_draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=12)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    pad = OUTLINE_WIDTH + 10
    img_w = text_w + pad * 2
    img_h = text_h + pad * 2

    img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    x = pad
    y = pad

    for dx in range(-OUTLINE_WIDTH, OUTLINE_WIDTH + 1):
        for dy in range(-OUTLINE_WIDTH, OUTLINE_WIDTH + 1):
            if dx * dx + dy * dy <= OUTLINE_WIDTH * OUTLINE_WIDTH:
                draw.multiline_text(
                    (x + dx, y + dy), wrapped, font=font,
                    fill=OUTLINE_COLOR, spacing=12, align="center",
                )

    draw.multiline_text(
        (x, y), wrapped, font=font,
        fill=FONT_COLOR, spacing=12, align="center",
    )

    return np.array(img)


def create_text_clip(text, duration, start_time):
    img_array = render_text_image(text)
    clip = (
        ImageClip(img_array, duration=duration)
        .with_position(("center", "center"))
        .with_start(start_time)
        .with_effects([
            vfx.CrossFadeIn(TEXT_FADE_DURATION),
            vfx.CrossFadeOut(TEXT_FADE_DURATION),
        ])
    )
    return clip
