#!/usr/bin/env python3
"""
intake.py - Process new ideas from intake.md into ideas.json

Usage:
    python intake.py

Reads bullet points from intake.md, auto-assigns category/tags/effort,
asks interactively when confidence is low, appends to ideas.json, and
clears intake.md.
"""

import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
IDEAS_FILE = SCRIPT_DIR / "ideas.json"
INTAKE_FILE = SCRIPT_DIR / "intake.md"

# Keyword rules for auto-classification
CATEGORY_RULES = {
    "art": {
        "keywords": ["video", "montage", "film", "edit", "shoot", "footage", "amv", "voiceover", "cinemat"],
        "weight": 2,
    },
    "learning": {
        "keywords": ["learn", "tutorial", "study", "course", "hands on", "understand"],
        "weight": 1.5,
    },
    "code": {
        "keywords": ["app", "website", "tool", "bot", "api", "program", "build", "web", "android", "ios"],
        "weight": 1,  # default fallback
    },
}

TAG_RULES = {
    "web": ["website", "web page", "web app", "browser", "html", "react", "next.js", "frontend"],
    "mobile": ["app", "android", "ios", "phone", "mobile", "widget"],
    "android": ["android", "nothing phone"],
    "ai-ml": ["ai", "ml", "llm", "machine learning", "neural", "model", "generative", "gpt", "deep learning"],
    "video": ["video", "montage", "film", "footage", "amv", "animation"],
    "music": ["music", "song", "beat", "instrument", "fl studio", "audio", "metronome"],
    "tool": ["tool", "utility", "manager", "tracker", "calculator", "downloader", "converter"],
    "fun": ["fun", "game", "satisfying", "random", "vibes", "bouncing"],
    "productivity": ["productivity", "task", "reminder", "track", "planner", "organiz"],
    "solve-my-problem": ["my own", "solve my", "for myself", "personal"],
    "portfolio": ["portfolio", "showcase", "impressive", "big project"],
    "creative-coding": ["fractal", "generative art", "procedural", "simulation", "creative cod"],
    "signal-processing": ["signal", "separation", "frequency", "fourier"],
    "systems": ["os", "kernel", "low-level", "barebones"],
    "desktop": ["desktop", "electron", "native app"],
}

EFFORT_RULES = {
    "weekend": ["simple", "basic", "quick", "small", "counter", "just a"],
    "major": ["big", "great project", "major", "complex", "huge", "multi-month"],
}


def load_ideas():
    """Load existing ideas from ideas.json."""
    if IDEAS_FILE.exists():
        with open(IDEAS_FILE, "r") as f:
            return json.load(f)
    return []


def save_ideas(ideas):
    """Save ideas back to ideas.json."""
    with open(IDEAS_FILE, "w") as f:
        json.dump(ideas, f, indent=2, ensure_ascii=False)
        f.write("\n")


def parse_intake():
    """Parse intake.md into a list of raw idea strings."""
    if not INTAKE_FILE.exists():
        print(f"No {INTAKE_FILE.name} found. Create it and add bullet-point ideas.")
        sys.exit(1)

    content = INTAKE_FILE.read_text().strip()
    if not content:
        print(f"{INTAKE_FILE.name} is empty. Add some ideas first!")
        sys.exit(0)

    ideas_raw = []
    current_idea = None

    for line in content.split("\n"):
        # Skip headings
        if line.startswith("#"):
            continue
        # Top-level bullet
        if re.match(r"^\s*[-*]\s+", line):
            if current_idea is not None:
                ideas_raw.append(current_idea.strip())
            current_idea = re.sub(r"^\s*[-*]\s+", "", line)
        # Sub-bullet or continuation
        elif current_idea is not None and line.strip():
            current_idea += "\n" + line
        # Blank line — still part of the current idea if indented content follows
        elif current_idea is not None and not line.strip():
            current_idea += "\n"

    if current_idea is not None:
        ideas_raw.append(current_idea.strip())

    return ideas_raw


def score_keywords(text, keywords):
    """Count how many keywords match in the text."""
    text_lower = text.lower()
    return sum(1 for kw in keywords if kw in text_lower)


def guess_category(text):
    """Guess category with confidence."""
    text_lower = text.lower()
    scores = {}
    for cat, rule in CATEGORY_RULES.items():
        raw_score = score_keywords(text_lower, rule["keywords"])
        scores[cat] = raw_score * rule["weight"]

    best = max(scores, key=scores.get)
    best_score = scores[best]

    # Confidence: high if clear winner, low if tied or no keywords matched
    second_best = sorted(scores.values(), reverse=True)[1] if len(scores) > 1 else 0
    if best_score == 0:
        return "code", "low"  # default to code
    elif best_score - second_best >= 1:
        return best, "high"
    else:
        return best, "low"


def guess_tags(text):
    """Guess tags based on keyword matching."""
    text_lower = text.lower()
    matched = []
    for tag, keywords in TAG_RULES.items():
        if score_keywords(text_lower, keywords) > 0:
            matched.append(tag)
    return matched


def guess_effort(text):
    """Guess effort level. Defaults to side-project."""
    text_lower = text.lower()
    for effort, keywords in EFFORT_RULES.items():
        if score_keywords(text_lower, keywords) > 0:
            return effort, "high"
    return "side-project", "default"


def extract_title(text):
    """Extract a title from the first line/sentence of the idea."""
    first_line = text.split("\n")[0].strip()
    # If it's short enough, use as-is
    if len(first_line) <= 60:
        return first_line
    # Try to cut at first sentence end
    for delim in [". ", " - ", " — ", " (", ","]:
        idx = first_line.find(delim)
        if 10 < idx < 60:
            return first_line[:idx]
    # Just truncate
    return first_line[:57] + "..."


def ask_user(prompt, options=None, default=None):
    """Ask the user a question interactively."""
    if options:
        print(f"\n  {prompt}")
        for i, opt in enumerate(options, 1):
            marker = " (default)" if opt == default else ""
            print(f"    {i}. {opt}{marker}")
        while True:
            answer = input("  > ").strip()
            if not answer and default:
                return default
            if answer.isdigit() and 1 <= int(answer) <= len(options):
                return options[int(answer) - 1]
            if answer in options:
                return answer
            print("  Invalid choice. Try again.")
    else:
        answer = input(f"  {prompt} [{default}]: ").strip()
        return answer if answer else default


def ask_tags(suggested, text):
    """Ask user to confirm or edit tags."""
    print(f"\n  Suggested tags: {suggested}")
    print(f"  (for: \"{text[:80]}{'...' if len(text) > 80 else ''}\")")
    answer = input("  Accept? (y/edit/add tags comma-separated) [y]: ").strip().lower()
    if not answer or answer == "y":
        return suggested
    else:
        # Treat input as comma-separated tags to replace
        new_tags = [t.strip() for t in answer.split(",") if t.strip()]
        if new_tags:
            return new_tags
        return suggested


def get_next_id(ideas):
    """Get the next available ID."""
    if not ideas:
        return 1
    return max(idea["id"] for idea in ideas) + 1


def process_idea(raw_text, existing_ideas):
    """Process a single raw idea text into a structured idea dict."""
    print(f"\n{'='*60}")
    print(f"  NEW IDEA: {raw_text[:100]}{'...' if len(raw_text) > 100 else ''}")
    print(f"{'='*60}")

    # Title
    title = extract_title(raw_text)
    print(f"\n  Title: \"{title}\"")
    title_input = input("  Keep title? (enter to keep, or type new): ").strip()
    if title_input:
        title = title_input

    # Category
    category, confidence = guess_category(raw_text)
    if confidence == "low":
        category = ask_user(
            f"Category? (guessed '{category}' but not sure)",
            options=["code", "art", "learning"],
            default=category,
        )
    else:
        print(f"  Category: {category}")

    # Tags
    tags = guess_tags(raw_text)
    if not tags:
        tags = ask_tags([], raw_text)
    else:
        # Only ask if we want to confirm when there are many or few
        if len(tags) <= 1:
            tags = ask_tags(tags, raw_text)
        else:
            print(f"  Tags: {tags}")
            confirm = input("  Okay? (y/edit) [y]: ").strip().lower()
            if confirm and confirm != "y":
                tags = [t.strip() for t in confirm.split(",") if t.strip()]

    # Effort
    effort, effort_conf = guess_effort(raw_text)
    if effort_conf == "default":
        print(f"  Effort: side-project (default)")
    else:
        print(f"  Effort: {effort}")

    next_id = get_next_id(existing_ideas)

    return {
        "id": next_id,
        "title": title,
        "description": raw_text,
        "category": category,
        "effort": effort,
        "tags": tags,
        "status": "idea",
        "link": None,
        "reason": None,
    }


def clear_intake():
    """Clear the intake file after processing."""
    INTAKE_FILE.write_text("")


def main():
    print("=" * 60)
    print("  IDEA INTAKE PROCESSOR")
    print("=" * 60)

    raw_ideas = parse_intake()
    print(f"\n  Found {len(raw_ideas)} idea(s) in {INTAKE_FILE.name}\n")

    existing_ideas = load_ideas()
    new_ideas = []

    for raw in raw_ideas:
        idea = process_idea(raw, existing_ideas + new_ideas)
        new_ideas.append(idea)
        print(f"\n  --> Added: \"{idea['title']}\" [{idea['category']}] [{idea['effort']}] {idea['tags']}")

    if new_ideas:
        all_ideas = existing_ideas + new_ideas
        save_ideas(all_ideas)
        clear_intake()
        print(f"\n{'='*60}")
        print(f"  Done! Added {len(new_ideas)} idea(s) to {IDEAS_FILE.name}")
        print(f"  Cleared {INTAKE_FILE.name}")
        print(f"  Total ideas: {len(all_ideas)}")
        print(f"{'='*60}\n")
    else:
        print("\n  No ideas to process.")


if __name__ == "__main__":
    main()
