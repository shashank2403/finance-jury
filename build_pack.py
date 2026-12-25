"""Build the paste-ready jury files in dist/, or start a review from the terminal.

  python3 build_pack.py start                   asks a few questions, copies the right prompt to the clipboard
  python3 build_pack.py                         rebuild everything in dist/
  python3 build_pack.py list                    list members, numbered
  python3 build_pack.py panel 3 grover marks 14 credit
                                                your own panel, full cards
  python3 build_pack.py panel --compact 3 grover marks 14 credit
                                                your own panel, compact (ChatGPT Free)

Members can be given by number or by first or last name, in any mix (see `list`).
Prompts are written to dist/custom/ and, on a Mac, copied to the clipboard.
Python 3.8+, standard library only.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
MASTER = "01_MASTER_PROMPT.md"
MASTER_COMPACT = "01_MASTER_PROMPT_COMPACT.md"
BENCH = "BENCH.md"
FACTS = "BASIC_FACTS.md"
PRESENTER = "PRESENTER.md"
CARD_DIRS = ["cards/people", "cards/roles"]

# Ready-made panels: file name -> (title, members). Keep in step with "Panels that work" in BENCH.md
# and with TASKS below.
PANELS = {
    "pf_model": ("Project finance model (mix)",
                 ["credit_officer", "technical_adviser", "model_auditor", "howard_marks", "sumant_sinha"]),
    "credit_committee": ("Credit committee (job roles)",
                         ["credit_officer", "technical_adviser", "discom_risk", "rating_analyst"]),
    "company": ("Indian renewables company or IPO (mostly real people)",
                ["aswath_damodaran", "sumant_sinha", "ashneer_grover", "michael_burry", "rating_analyst"]),
    "pitch_deck": ("Startup or new-technology pitch deck (real people)",
                   ["ashneer_grover", "peter_thiel", "jigar_shah", "nikhil_kamath", "nassim_taleb"]),
    "policy_news": ("Policy or macro news (mix)",
                    ["raghuram_rajan", "mark_carney", "donald_trump", "howard_marks", "discom_risk"]),
    "premortem": ("Pre-mortem on a deal (mix)",
                  ["nassim_taleb", "michael_burry", "discom_risk", "technical_adviser", "sumant_sinha"]),
    "tech_energy": ("Storage, new energy technology and power demand (mostly real people)",
                    ["elon_musk", "bill_gates", "warren_buffett", "michael_burry", "technical_adviser"]),
    "contract": ("Contract or clause review (job roles)",
                 ["lenders_counsel", "credit_officer", "discom_risk", "rating_analyst"]),
}

# What the `start` menu calls each ready-made panel.
TASKS = {
    "pf_model": "A project finance model or deal summary",
    "credit_committee": "A credit note, for a lender's decision",
    "company": "An Indian renewables company or IPO",
    "pitch_deck": "A startup or new-technology pitch deck",
    "policy_news": "Policy or macro news",
    "premortem": "A deal you are about to commit to",
    "tech_energy": "Storage, new energy technology or power demand",
    "contract": "A contract or clause (PPA, term sheet, LC, loan agreement)",
}
MEETINGS = ["standard review", "pre-mortem (it failed three years later; why?)",
            "attack (break the thesis)", "credit committee (lender's view)",
            "document review (contract clauses)"]
AIS = ["Claude Project", "ChatGPT Go or Plus", "ChatGPT Free"]
WORK_SUFFIXES = {"", ".txt", ".md", ".csv", ".tsv"}
FILLER = {"and", "the", "plus", "&"}

# Sections kept in compact cards. Everything else (blind spots, clashes, sources) is dropped.
COMPACT_KEEP = {
    "How he sees the world", "What he goes after first", "How he talks",
    "Positions to argue from", "What he would look up",
    "What they protect", "What they go after first", "How they talk at the table",
    "Their checklist", "Rules and thresholds they quote", "What they would look up", "Red flags",
}
# BASIC_FACTS sections dropped from the compact file (the compact master covers them).
FACTS_COMPACT_DROP = {"Always refresh live (search and cite each run)", "Where to look first (live research)"}


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8").strip()


def cards():
    found = {}
    for folder in CARD_DIRS:
        for path in sorted((ROOT / folder).glob("*.md")):
            found[path.stem] = "{}/{}".format(folder, path.name)
    return found


def split_sections(text):
    """Return (head, [(heading, body), ...]) for '## ' sections."""
    parts = re.split(r"\n## ", "\n" + text.strip())
    head = parts[0].strip()
    sections = []
    for part in parts[1:]:
        heading, _, body = part.partition("\n")
        sections.append((heading.strip(), body.strip()))
    return head, sections


def compact_card(text):
    head, sections = split_sections(text)
    kept = ["## {}\n{}".format(h, b) for h, b in sections if h in COMPACT_KEEP]
    return "\n\n".join([head] + kept)


def compact_facts(text):
    head, sections = split_sections(text)
    out = [head]
    for heading, body in sections:
        if heading in FACTS_COMPACT_DROP:
            continue
        lines = [ln for ln in body.splitlines() if not ln.startswith("Source:")]
        out.append("## {}\n{}".format(heading, "\n".join(lines).strip()))
    return "\n\n".join(out)


def bench_rows(members):
    rows = []
    for line in read(BENCH).splitlines():
        if line.startswith("|") and any("/{}.md".format(m) in line for m in members):
            cells = [c.strip() for c in line.strip("|").split("|")]
            rows.append("- {}: {}. Best on: {}.".format(cells[0], cells[1], cells[2]))
    return "\n".join(rows)


def member_name(stem):
    text = read(cards()[stem])
    return text.splitlines()[0].lstrip("# ").strip()


PRESENTERS = {
    "Analyst": "knows the work in detail, direct and plain",
    "Deal lead": "senior, market and commercial view",
    "Sponsor CFO": "the developer's view, pushes back",
    "Founder": "knows the business, optimistic",
}
# Suggested presenter per panel; anything not listed gets the Analyst.
DEFAULT_PRESENTER = {"credit_committee": "Sponsor CFO", "contract": "Sponsor CFO", "pitch_deck": "Founder",
                     "premortem": "Deal lead", "tech_energy": "Deal lead"}


def presenter_text(persona):
    """Shared presenter rules plus the one chosen persona (saves tokens)."""
    head, sections = split_sections(read(PRESENTER))
    kept = ["## {}\n{}".format(h, b) for h, b in sections if h in ("Rules", persona)]
    return "\n\n".join([head] + kept)


def panel_text(title, members, compact, persona="Analyst"):
    all_cards = cards()
    if persona == "Sponsor CFO":
        members = [m for m in members if m != "sponsor_cfo"]
    names = ", ".join(member_name(m) for m in members)
    header = (
        "# Jury panel: {}\n\n"
        "This chat's panel is fixed: {}. These instructions replace Step 1 and Step 2 of the "
        "master prompt below. Ask only which kind of meeting the analyst wants (A to E), unless "
        "they already said; skip the other setup questions. Do not ask for card files and do not "
        "research extra members: if the analyst asks for someone not in this file, say this file "
        "does not include them and offer to carry on with this panel. The presenter persona is fixed too."
    ).format(title, names)
    if compact:
        body = [read(MASTER_COMPACT), presenter_text(persona), compact_facts(read(FACTS)), "# Member cards"]
        body += [compact_card(read(all_cards[m])) for m in members]
    else:
        body = [read(MASTER), presenter_text(persona), read(FACTS), "# Panel\n\n" + bench_rows(members), "# Member cards"]
        body += [read(all_cards[m]) for m in members]
    return "\n\n".join([header] + body) + "\n"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".new")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    tmp.replace(path)


def size(text):
    return len(text.split()), round(len(text) / 4)


def build_all():
    all_cards = cards()
    every = [read(all_cards[k]) for k in all_cards]
    outputs = {
        "claude_project/INSTRUCTIONS.md": read(MASTER) + "\n\n" + read(PRESENTER) + "\n",
        "claude_project/KNOWLEDGE.md": "\n\n".join([read(BENCH), read(FACTS), "# Member cards"] + every) + "\n",
        "JURY_FULL.md": "\n\n".join([read(MASTER), read(PRESENTER), read(BENCH), read(FACTS), "# Member cards"] + every) + "\n",
    }
    for key, (title, members) in PANELS.items():
        missing = [m for m in members if m not in all_cards]
        if missing:
            sys.exit("Panel {} names a missing card: {}".format(key, ", ".join(missing)))
        if key not in TASKS:
            sys.exit("Panel {} has no entry in TASKS".format(key))
        outputs["panels/{}.md".format(key)] = panel_text(title, members, False, DEFAULT_PRESENTER.get(key, "Analyst"))
        outputs["compact/{}.md".format(key)] = panel_text(title, members, True, DEFAULT_PRESENTER.get(key, "Analyst"))

    rows = ["| File | Words | Tokens (approx.) |", "|---|---|---|"]
    for rel, text in outputs.items():
        write(DIST / rel, text)
        words, tokens = size(text)
        rows.append("| dist/{} | {:,} | {:,} |".format(rel, words, tokens))
        print("{:<40} {:>7,} words  ~{:>7,} tokens".format("dist/" + rel, words, tokens))
    write(DIST / "SIZES.md", "# File sizes\n\nGenerated by build_pack.py. Tokens are estimated as characters / 4.\n\n"
          + "\n".join(rows) + "\n")
    print("cards: {}  panels: {}".format(len(all_cards), len(PANELS)))


def pick(text):
    """Turn numbers and name words (first or last name, any mix) into card names."""
    stems = list(cards())
    chosen, problems = [], []
    for token in re.split(r"[,\s]+", text.lower()):
        if not token or token in FILLER:
            continue
        if token.isdigit():
            hits = [stems[int(token) - 1]] if 1 <= int(token) <= len(stems) else []
        else:
            key = token.replace("-", "_")
            hits = [s for s in stems if key in s.split("_")]
            if not hits and len(key) >= 3:
                hits = [s for s in stems if any(part.startswith(key) for part in s.split("_"))]
        if len(hits) != 1:
            problems.append("'{}' matches {}".format(token, ", ".join(hits) if hits else "nothing"))
        elif hits[0] not in chosen:
            chosen.append(hits[0])
    return chosen, problems


def resolve(names):
    chosen, problems = pick(" ".join(names))
    if problems:
        sys.exit("Not understood: {}. Run: python3 build_pack.py list".format("; ".join(problems)))
    if not 2 <= len(chosen) <= 7:
        sys.exit("Pick 2 to 7 members.")
    return chosen


def copy_to_clipboard(text):
    if sys.platform != "darwin":
        return False
    try:
        subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def clipboard_text():
    if sys.platform != "darwin":
        return ""
    try:
        return subprocess.run(["pbpaste"], stdout=subprocess.PIPE, check=True).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return ""


def build_custom(args):
    compact = "--compact" in args
    names = [a for a in args if a != "--compact"]
    members = resolve(names)
    title = "Custom panel" + (" (compact)" if compact else "")
    text = panel_text(title, members, compact)
    path = DIST / "custom" / ("{}{}.md".format("_".join(members), "_compact" if compact else ""))
    write(path, text)
    words, tokens = size(text)
    print("{}  {:,} words  ~{:,} tokens".format(path.relative_to(ROOT), words, tokens))
    if copy_to_clipboard(text):
        print("Copied to the clipboard. Paste it into a new chat.")


def ask(question, options, default=None):
    print("\n" + question + ("" if default is None else " (Enter = {})".format(default + 1)))
    for number, option in enumerate(options, 1):
        print("  {}) {}".format(number, option))
    while True:
        answer = input("> ").strip()
        if not answer and default is not None:
            return default
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return int(answer) - 1
        print("Type a number from 1 to {}.".format(len(options)))


def ask_members():
    print("\nMembers:")
    list_members()
    print("Type 2 to 7 members by number or name, in any mix. Example: 3 grover marks 14 credit")
    while True:
        chosen, problems = pick(input("> "))
        if problems:
            print("Not understood: " + "; ".join(problems))
        elif not 2 <= len(chosen) <= 7:
            print("Pick 2 to 7 members (you picked {}).".format(len(chosen)))
        else:
            return chosen


def ask_work():
    print("\nYour work. Enter = I will paste or attach it in the chat myself.")
    print("c = take it from the clipboard (copy it first). Or give the path of a text file.")
    while True:
        answer = input("> ").strip().strip("'\"").replace("\\ ", " ")
        if not answer:
            return ""
        if answer.lower() == "c":
            text = clipboard_text().strip()
            if text:
                return text
            print("The clipboard is empty, or clipboard reading works on a Mac only.")
            continue
        path = Path(answer).expanduser()
        if path.suffix.lower() not in WORK_SUFFIXES:
            print("Only text files (.txt, .md, .csv) work here. For Excel, copy the key ranges and use c, "
                  "or give the Excel file to the AI itself.")
        elif not path.is_file():
            print("No file at that path.")
        else:
            return path.read_text(encoding="utf-8", errors="replace").strip()


def start():
    all_cards = cards()
    keys = list(PANELS)
    task = ask("What are you reviewing?", [TASKS[k] for k in keys] + ["Something else: I will pick the members"])
    if task < len(keys):
        title, members = PANELS[keys[task]]
    else:
        title, members = "Custom panel", ask_members()
    suggested = DEFAULT_PRESENTER.get(keys[task], "Analyst") if task < len(keys) else "Analyst"
    personas = list(PRESENTERS)
    persona = personas[ask("Who presents your side?", ["{}: {}".format(k, v) for k, v in PRESENTERS.items()],
                           default=personas.index(suggested))]
    if persona == "Sponsor CFO":
        members = [m for m in members if m != "sponsor_cfo"]
    ai = ask("Which AI will you paste into?", AIS)
    if task < len(keys) and keys[task] == "contract":
        meeting = 4
    else:
        meeting = ask("Which meeting?", MEETINGS)
    work = ask_work()

    letter = "ABCDE"[meeting]
    meeting_name = MEETINGS[meeting].split(" (")[0]
    roles = {all_cards[m].startswith("cards/roles") for m in members}
    who = "B" if roles == {True} else "A" if roles == {False} else "C"
    names = ", ".join(member_name(m) for m in members)
    if ai == 0:
        text = "{}, {}, members: {}, presenter: {}".format(who, letter, names, persona)
        if work:
            text += "\n\nMy work:\n\n" + work
        step = "Open a chat in your Jury project and paste. " + (
            "Your work is included." if work else "Then paste your work underneath.")
    else:
        text = panel_text(title, members, ai == 2, persona)
        text += "\n# The analyst's setup\n\nThe analyst has already chosen the meeting: {}, {}. ".format(letter, meeting_name)
        text += "Setup is done, so ask no setup questions. "
        if work:
            text += "Their work is below. Run the meeting now.\n\n# The analyst's work\n\n" + work + "\n"
        else:
            text += "Their work comes in their next message. Reply with one short line saying you are ready, and nothing else.\n"
        step = "Open a new chat with web search on and paste. " + (
            "Your work is included." if work else "Send it, then paste your work in the next message.")

    words, tokens = size(text)
    path = DIST / "custom" / "jury_last.md"
    write(path, text + "\n")
    print("\nMembers: " + names)
    print("Meeting: {}, {}".format(letter, meeting_name))
    print("Presenter: " + persona)
    print("Size: about {:,} tokens".format(tokens))
    if ai == 2 and tokens > 20000:
        print("Warning: ChatGPT Free holds about 27,000 tokens in total, so this leaves little room for the reply.")
    if copy_to_clipboard(text):
        print("Copied to the clipboard. " + step)
    else:
        print("Saved to {} (copying to the clipboard works on a Mac only). {}".format(path.relative_to(ROOT), step))


def list_members():
    for number, stem in enumerate(cards(), 1):
        print("{:>2}) {}".format(number, member_name(stem)))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if not argv:
        start()
    elif argv[0] == "start":
        start()
    elif argv[0] == "build":
        build_all()
    elif argv[0] == "list":
        list_members()
    elif argv[0] == "panel":
        build_custom(argv[1:])
    else:
        sys.exit(__doc__)
