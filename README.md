# CCDV-F Field Guide

Study-plan site for the Anthropic Claude Certified Developer – Foundations (CCDV-F) exam, in the same style as
https://github.com/AhmedL3swy/ccar-f/. Content comes from CertSafari's free lessons:
https://www.certsafari.com/anthropic/claude-developer-foundations/learn

- 8 domains, 25 lessons (45 pages), 188 checkpoint questions.
- Each lesson has four tick-boxes (Summary, Decisions & terms, Exam traps, Practice questions → CertSafari quiz), and its pop-up also holds the full lesson text and checkpoint questions.
- Progress, folded domains, bookmarks, quiz mode and theme are kept in the browser's localStorage.

Open `index.html` via any static host, or locally: `python -m http.server` then http://localhost:8000.

Rebuild after editing `data/lessons.json` / `data/struct.json`: `python src/build.py`.
- Summary, decisions, terms and traps are AI-written from the lesson text (data/gen/*.json); lesson text, key concepts and checkpoints are scraped from CertSafari.
- Egyptian Arabic (data/gen/*.ar.json, AI-translated) for the summary, key concept, objectives, decisions, terms, traps and tips; the ع button on each row switches it. Lesson text and checkpoints are English only.
