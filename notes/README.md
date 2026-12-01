# Notes

> The hand-written part of the org brain: what people and agents decide is worth keeping, one fact per note, in the README context engine's note format.

Everything else in the brain is read from the repository in place or generated (`brain/`, `context/`). A note is written here, by hand or with `python3 scripts/brain/brain.py save "Title" "Body" --tag … --source …`, and committed in a pull request; the next `build` links it into the hot cache, the index and the graph. bamr87/README collects this folder too, so a note here is also part of the fleet brain.

A note opens with README's front matter, which `brain.py check` holds it to:

```yaml
---
title: Why the apex is a client-side redirect
kind: note
category: notes
tags:
  - brain/note
  - decisions
sources:
  - docs/domains-and-email.md
---
```

Then a `# Title`, the body, and a `## Sources` list of wikilinks to the pages the note rests on. Link to other notes and pages with path wikilinks (`[[docs/constitution|constitution]]`).

| Note | What it holds |
| --- | --- |
| [`org-operating-rules.md`](org-operating-rules.md) | How any agent contributes to any org repository |
