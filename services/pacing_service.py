import math


def run(payload: dict) -> dict:
    slides = max(1, int(payload.get("slides", 10)))
    words = max(0, int(payload.get("words", 600)))
    wpm = max(60, int(payload.get("wpm", 125)))
    seconds_per_slide = max(15, int(payload.get("seconds_per_slide", 60)))

    script_minutes = words / wpm
    slide_minutes = (slides * seconds_per_slide) / 60
    recommended_minutes = round(max(script_minutes, slide_minutes), 1)
    return {
        "slides": slides,
        "words": words,
        "wpm": wpm,
        "script_minutes": round(script_minutes, 1),
        "slide_minutes": round(slide_minutes, 1),
        "recommended_minutes": recommended_minutes,
        "recommended_seconds_total": math.ceil(recommended_minutes * 60),
    }
