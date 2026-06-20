# Project Ideas

A personal repository to store, organize, and track project ideas so they don't get lost in time.

**Browse ideas:** [arushsharma24.github.io/project-ideas](https://arushsharma24.github.io/project-ideas)

## Structure

| File | Purpose |
|------|---------|
| `ideas.json` | Source of truth. All ideas with metadata (category, effort, tags, status). |
| `index.html` | Static GitHub Pages site to filter and browse ideas. |
| `intake.md` | Scratchpad — dump new ideas here as bullet points. |
| `intake.py` | Script to process `intake.md` into `ideas.json`. |

## Adding New Ideas

1. Write ideas in `intake.md` as bullet points:

```markdown
- An app that tracks how much water I drink and reminds me
- A website to visualize sorting algorithms, make it pretty
  - maybe add sound to each comparison
- Short film about my college campus
```

2. Run the intake script:

```bash
python intake.py
```

3. The script will:
   - Auto-assign category, tags, and effort (defaults to `side-project`)
   - Ask you interactively if it's unsure about category or tags
   - Append structured ideas to `ideas.json`
   - Clear `intake.md`

## Schema

Each idea in `ideas.json`:

```json
{
  "id": 1,
  "title": "Short label for display",
  "description": "Original raw text, preserved verbatim",
  "category": "code | art | learning",
  "effort": "weekend | side-project | major",
  "tags": ["web", "mobile", "ai-ml", "fun", ...],
  "status": "idea | ongoing | done | dropped",
  "link": "https://github.com/... (if exists)",
  "reason": "why dropped (if applicable)"
}
```

## Stats

- **30 active ideas** (idea + ongoing + done)
- **19 dropped ideas** (kept for reference)
- Categories: code, art, learning
- Effort levels: weekend (do it in a day), side-project (1-4 weeks), major (month+)
