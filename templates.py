"""
Video style templates for different platforms and aesthetics.
Use with: python main.py --template gaming
"""

TEMPLATES = {
    "gaming": {
        "description": "Bold neon text over gameplay footage — high energy",
        "font_size": 75,
        "font_color": (255, 255, 255, 255),
        "outline_color": (0, 0, 0, 255),
        "outline_width": 5,
        "text_fade_duration": 0.3,
        "padding_between_facts": 0.8,
        "music_volume": 0.10,
        "background_keywords": ["gaming", "action"],
        "text_position": "center",
    },
    "asmr": {
        "description": "Soft white text over satisfying/ASMR clips — calm and clean",
        "font_size": 65,
        "font_color": (255, 255, 255, 255),
        "outline_color": (50, 50, 50, 200),
        "outline_width": 3,
        "text_fade_duration": 0.7,
        "padding_between_facts": 1.5,
        "music_volume": 0.08,
        "background_keywords": ["asmr", "satisfying"],
        "text_position": "center",
    },
    "nature": {
        "description": "Clean text over nature footage — educational vibe",
        "font_size": 68,
        "font_color": (255, 255, 255, 255),
        "outline_color": (20, 60, 20, 255),
        "outline_width": 4,
        "text_fade_duration": 0.5,
        "padding_between_facts": 1.2,
        "music_volume": 0.12,
        "background_keywords": ["nature"],
        "text_position": "center",
    },
    "neon": {
        "description": "Cyan/pink neon glow text over dark abstract backgrounds",
        "font_size": 72,
        "font_color": (0, 255, 255, 255),
        "outline_color": (255, 0, 150, 255),
        "outline_width": 4,
        "text_fade_duration": 0.4,
        "padding_between_facts": 0.8,
        "music_volume": 0.15,
        "background_keywords": ["abstract", "neon"],
        "text_position": "center",
    },
    "dark": {
        "description": "Creepy/mystery facts — red text, dark backgrounds",
        "font_size": 70,
        "font_color": (255, 50, 50, 255),
        "outline_color": (0, 0, 0, 255),
        "outline_width": 5,
        "text_fade_duration": 0.6,
        "padding_between_facts": 1.0,
        "music_volume": 0.18,
        "background_keywords": ["dark", "abstract"],
        "text_position": "center",
    },
    "minimal": {
        "description": "Simple white-on-black, no distractions — text focused",
        "font_size": 80,
        "font_color": (255, 255, 255, 255),
        "outline_color": (0, 0, 0, 0),
        "outline_width": 0,
        "text_fade_duration": 0.5,
        "padding_between_facts": 1.0,
        "music_volume": 0.20,
        "background_keywords": [],
        "text_position": "center",
    },
}


def get_template(name):
    name = name.lower().strip()
    if name not in TEMPLATES:
        available = ", ".join(TEMPLATES.keys())
        raise ValueError(f"Unknown template '{name}'. Available: {available}")
    return TEMPLATES[name]


def list_templates():
    print("\nAvailable templates:\n")
    for name, t in TEMPLATES.items():
        print(f"  {name:12s} — {t['description']}")
    print()


def apply_template(template):
    """Returns a dict of config overrides from a template."""
    import config
    overrides = {}
    mapping = {
        "font_size": "FONT_SIZE",
        "font_color": "FONT_COLOR",
        "outline_color": "OUTLINE_COLOR",
        "outline_width": "OUTLINE_WIDTH",
        "text_fade_duration": "TEXT_FADE_DURATION",
        "padding_between_facts": "PADDING_BETWEEN_FACTS",
        "music_volume": "MUSIC_VOLUME",
    }
    for tkey, ckey in mapping.items():
        if tkey in template:
            setattr(config, ckey, template[tkey])
            overrides[ckey] = template[tkey]
    return overrides
