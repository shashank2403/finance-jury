# Changelog

## 1.1 (31 December 2026)

- Rename the local folder to FinanceJury and keep the existing `jury` command pointing to the new location.
- Keep spreadsheet addresses for specific technical points in the meeting and precise references in the report. Other discussion focuses on the implications.
- Check the submission before choosing discussion topics. State verification limits and research only facts that could change the verdict.
- Combine each finding and next check with its type, severity and confidence. Weigh expertise against direct evidence and allow unanimous verdicts.
- Add same-chat re-review. Select option 10 at the first `jury` question to check revisions against prior findings without selecting a new panel.
- Tailor preset checks and compact reference sections by task. Fixed panels skip redundant setup. ChatGPT prompts from `jury` include only the chosen meeting rules.
- Update the build instructions, document the existing jury launcher and regenerate the shared packs.

## 1.0 (December 2026)

First release.

- Master prompt: setup questions (real people, job roles or a mix; meeting type; who picks), live evidence table and arithmetic checks, raw meeting transcript, candour rules against flattery, report with consensus, splits, minority report, verdicts, fixes and open questions.
- Four meetings: standard review, pre-mortem, attack, credit committee.
- 21 cards: 15 real people and 6 project finance job roles, written from sourced notes (in `card_sources/`).
- `BASIC_FACTS.md`: stable basics of Indian power and project finance, plus US basics.
- `build_pack.py` builds a Claude Project set, a full single file, seven ready-made panels in full and compact sizes, and custom panels.
- Compact master prompt and cards for ChatGPT Free.
- Meeting flow rules: the meeting follows three or four deciding issues, each turn picks up the one before, and echo turns (one-liners that only punch up the last speaker) are capped.
- Meeting polish: members cite check results instead of reading the working aloud, questions to the analyst are capped and get a reaction, punchlines and closing verdict rounds are limited.
- Panel files override the master prompt's setup steps, and credit committee works without a sponsor CFO on the panel.
- `build_pack.py start` (aliased as `jury`): terminal questions pick the panel, AI and meeting, take your work from the clipboard or a text file, and copy the finished prompt. Custom panels accept member numbers or names in any mix.
- Document review mode (meeting E) with a lenders' counsel card and a `contract` panel.
- A Presenter seat (analyst, deal lead, sponsor CFO or founder) argues your side; members debate first and call on it at an impasse (`PRESENTER.md`).
- Rough worked calculation when a case turns on a number nobody has.
- Three sample runs in `sample_runs/`.
