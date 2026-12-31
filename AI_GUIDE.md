# AI guide

Read this before changing the pack. It is plain Markdown plus one build script (Python 3.8+, standard library). No app, no server.

## What it is

A prompt pack the user pastes or uploads into Claude or ChatGPT. The master prompt makes the chat AI ask setup questions, collect live evidence by web search, write a raw transcript of a jury meeting in the members' voices, then report consensus, splits, a minority report, verdicts, fixes and open questions. Members are real people or project finance job roles, each with a card. The candour section forbids flattery and softened verdicts.

## File map

| File | Role |
|---|---|
| 01_MASTER_PROMPT.md | All behaviour for the full pack, Claude Project and panel files |
| 01_MASTER_PROMPT_COMPACT.md | The same rules, shorter, for compact files. Assumes the panel is fixed |
| PRESENTER.md | The Presenter seat that answers for the analyst. Included in every built file, not a selectable member |
| BENCH.md | One row per member (lens, best on, card path) and the ready-made panels |
| BASIC_FACTS.md | Stable Indian power and PF basics, US basics, refresh list, preferred sources |
| cards/people/*.md, cards/roles/*.md | 15 real-person cards and 7 role cards |
| build_pack.py | Builds dist/ and custom panels. Ready-made panels are in its PANELS dict |
| dist/ | Generated. Never edit by hand. Committed to Git except dist/custom/ |
| card_sources/ | The notes each card was written from (about 250 KB), one file per card group. Archive only, never pasted. Read the matching file before rewriting or refreshing a card |
| sample_runs/ | Three sample meetings (model review on ChatGPT Free, a pitch with a pushback follow-up, a credit committee) showing the expected output. After a prompt change, run one of these inputs again and compare |
| README.md, CHANGELOG.md, LICENSE, .gitignore | Repo files |

## What build_pack.py makes

- dist/claude_project/INSTRUCTIONS.md (the master prompt) and KNOWLEDGE.md (bench, facts, all cards).
- dist/JURY_FULL.md: everything in one file.
- dist/panels/<name>.md: fixed panel, master without panel setup, facts, roster and full cards.
- dist/compact/<name>.md: fixed panel, compact master without setup, selected fact sections and compact cards.
- dist/SIZES.md: word and token counts.
- `python3 build_pack.py panel [--compact] members...` writes dist/custom/ and copies to the clipboard on macOS. Members are numbers or first or last name words (see `pick()`).
- `python3 build_pack.py` (or `python3 build_pack.py start`) launches the menu. The user's `jury` alias calls the script with no arguments. The menu asks which task, which AI, which meeting and the work (clipboard or text file), then builds one prompt: a one-line answer for a Claude Project, or a panel file with the meeting pre-chosen and the work appended for ChatGPT. It writes dist/custom/jury_last.md. Excel files are refused on purpose. The task menu comes from TASKS, which must have one entry per PANELS key.

Fixed panels skip the setup sections in the masters. Keep each B to E rule on one line under `## Mode changes` with its letter. The terminal includes only the chosen rule for ChatGPT. Standalone files keep all modes. The first menu offers same-chat re-review as option 10. It uses the section named by REVIEW_HEADING in the full master. Keep that section identical in both masters.

Compact cards keep only the sections listed in COMPACT_KEEP in build_pack.py. If a card section is renamed, update COMPACT_KEEP, or the compact build silently drops it.

## Rules for cards

- People cards, in order: title, one-line who, How he sees the world, What he goes after first, How he talks, Positions to argue from, What he would look up, Where he is often wrong, Clashes on this bench, Sources line. Copy howard_marks.md.
- Role cards: title, seat line, What they protect, What they go after first, How they talk at the table, Their checklist, Rules and thresholds they quote, What they would look up, Red flags, Where they are often wrong, Clashes on this bench, Sources line. Copy credit_officer.md.
- 450 to 600 words. Every position has a source and year. Verbatim phrases only with a source, at most two per card.
- "How he talks" must state how blunt or courteous the person really is, with no softening and no added rudeness.
- Live numbers do not go in cards. Put what to search for under "What he would look up".
- Writing: plain English, straight quotes, sentence-case headings, no em-dashes, none of the banned words in the master prompt.

## Safe changes

- Add a member: write the card, add a BENCH row, add the name to README's bench list, run the build.
- Add or change a ready-made panel: keep PANELS, TASKS, TASK_CHECKS and COMPACT_TOPICS in build_pack.py in sync, then the "Panels that work" list in BENCH.md and the panel table in README.
- Change behaviour: edit 01_MASTER_PROMPT.md and make the same change in 01_MASTER_PROMPT_COMPACT.md. Keep the setup questions, evidence table, candour section, no-invented-quotes rule and confidentiality line in both.
- Refresh facts: edit BASIC_FACTS.md and its compile date.
- After any change: run `python3 build_pack.py build`, check it prints 22 cards and 8 panels (or the new counts), and check dist/SIZES.md. Compact files should stay under about 7,000 tokens and panel files under about 11,500. Add a CHANGELOG entry.

## Package and move

The pack is the whole folder, ready for `git init` (see README). For a zip, use Python's zipfile, not PowerShell Compress-Archive, so paths unpack cleanly on a Mac. Read every file into memory before writing the zip, write to a .new file, verify it, then rename.
