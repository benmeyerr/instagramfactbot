import json
import random


def load_facts(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    facts = data.get("facts", [])
    if not facts:
        raise ValueError(f"No facts found in {filepath}")
    return facts


def estimate_tts_duration(text, words_per_minute=140):
    word_count = len(text.split())
    return word_count / (words_per_minute / 60)


def select_facts_for_duration(facts, target_duration, padding):
    shuffled = facts[:]
    random.shuffle(shuffled)
    selected = []
    total = 0.0

    for fact in shuffled:
        est = estimate_tts_duration(fact)
        needed = est + (padding if selected else 0)
        if total + needed > target_duration:
            continue
        selected.append(fact)
        total += needed

    if not selected:
        selected.append(shuffled[0])

    return selected
