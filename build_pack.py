"""Build the paste-ready jury files in dist/, or start a review from the terminal.

  python3 build_pack.py start                   asks a few questions, copies the right prompt to the clipboard
  python3 build_pack.py build                   rebuild everything in dist/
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

# Re-review uses the original conversation. Offer it before asking for a new panel.
REVIEW_HEADING = "F. Re-review (only when requested)"

# One check per known task. A custom panel may cover any subject.
TASK_CHECKS = {
    "pf_model": "Trace operating assumptions through cash available for debt service to coverage and returns.",
    "credit_committee": "Check the repayment source, downside coverage and enforceability of lender protections.",
    "company": "Tie earnings to cash flow and check the valuation against filings and comparable businesses.",
    "pitch_deck": "Test customer claims, unit economics and the funding needed to reach the next milestone.",
    "policy_news": "Check the original announcement, effective date and who is actually affected.",
    "premortem": "Identify the dependencies that could fail and the first observable warning signs.",
    "tech_energy": "Trace performance claims to operating data and contracted revenue.",
    "contract": "Trace decisive terms through definitions, exceptions and remedies.",
}

# Sections kept in compact cards. Everything else (blind spots, clashes, sources) is dropped.
COMPACT_KEEP = {
    "How he sees the world", "What he goes after first", "How he talks",
    "Positions to argue from", "What he would look up",
    "What they protect", "What they go after first", "How they talk at the table",
    "Their checklist", "Rules and thresholds they quote", "What they would look up", "Red flags",
}
# BASIC_FACTS sections dropped from the compact file (the compact master covers them).
FACTS_COMPACT_DROP = {"Refresh only figures the verdict depends on", "Where to look first (live research)"}
# Keep the most relevant reference sections in each compact preset.
POWER = "Who is who in Indian power"
RISK = "Contract and risk basics"
DEBT = "Typical PF structure in India (typical, check deal)"
PRODUCTS = "Main product types"
US = "US basics"
COMPACT_TOPICS = {
    "pf_model": (RISK, DEBT),
    "credit_committee": (POWER, RISK, DEBT),
    "company": (POWER, DEBT, PRODUCTS),
    "pitch_deck": (PRODUCTS, US),
    "policy_news": (POWER, US),
    "premortem": (RISK, DEBT),
    "tech_energy": (PRODUCTS, US),
    "contract": (RISK, DEBT, US),
}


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


def compact_facts(text, task=None):
    head, sections = split_sections(text)
    topics = COMPACT_TOPICS.get(task)
    if topics and not set(topics).issubset(dict(sections)):
        raise ValueError("Check BASIC_FACTS headings for {}".format(task))
    out = [head]
    for heading, body in sections:
        if heading in FACTS_COMPACT_DROP or (topics and heading not in topics):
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


def panel_master(compact, meeting):
    """A fixed panel replaces setup. Keep all modes until the analyst picks one."""
    head, sections = split_sections(read(MASTER_COMPACT if compact else MASTER))
    # Only the full master has a third introductory paragraph about the full bench.
    parts = [head.partition("\n\nThe rest of this pack:")[0]]
    for heading, body in sections:
        if heading.startswith(("Step 1.", "Step 2.", "1. Ask first")):
            continue
        if heading == "Mode changes" and meeting is not None:
            if meeting == "A":
                continue
            rules = [line for line in body.splitlines() if line.startswith("- " + meeting + ". ")]
            if len(rules) != 1:
                raise ValueError("Missing or duplicate rule for meeting " + meeting)
            body = rules[0]
        # Setup is gone, so omit step numbers in the remaining headings.
        heading = re.sub(r"^(?:Step )?[0-9]+\. ", "", heading)
        parts.append("## {}\n\n{}".format(heading, body))
    return "\n\n".join(parts)


def panel_text(title, members, compact, persona="Analyst", task=None, meeting=None):
    all_cards = cards()
    if persona == "Sponsor CFO":
        members = [m for m in members if m != "sponsor_cfo"]
    names = ", ".join(member_name(m) for m in members)
    header = (
        "# Jury panel: {}\n\n"
        "Fixed panel: {}. Presenter fixed. If asked for anyone else, explain they are absent and "
        "offer to continue with this panel. Never request cards or research extra members."
    ).format(title, names)
    if meeting is None:
        header += (
            ' Ask only which meeting unless already chosen: A standard review, B pre-mortem, C attack, '
            'D credit committee, E document review. "You decide" means A.'
        )
    if not compact:
        header += " State each member's name and relevance in one line."
    if task:
        header += "\n\n" + TASK_CHECKS[task]
    body = [panel_master(compact, meeting), presenter_text(persona)]
    if compact:
        body += [compact_facts(read(FACTS), task), "# Member cards"]
        body += [compact_card(read(all_cards[m])) for m in members]
    else:
        body += [read(FACTS), "# Panel\n\n" + bench_rows(members), "# Member cards"]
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
        if key not in TASKS or key not in TASK_CHECKS or key not in COMPACT_TOPICS:
            sys.exit("Panel {} needs a task, check and compact topics".format(key))
        persona = DEFAULT_PRESENTER.get(key, "Analyst")
        outputs["panels/{}.md".format(key)] = panel_text(title, members, False, persona, task=key)
        outputs["compact/{}.md".format(key)] = panel_text(title, members, True, persona, task=key)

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


def ask(question, options, default=None, shortcut=None):
    print("\n" + question + ("" if default is None else " (Enter = {})".format(default + 1)))
    for number, option in enumerate(options, 1):
        print("  {}) {}".format(number, option))
    while True:
        answer = input("> ").strip()
        if shortcut and answer.upper() == shortcut:
            return len(options) - 1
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


def save_prompt(text, step, compact=False):
    _, tokens = size(text)
    path = DIST / "custom" / "jury_last.md"
    write(path, text + "\n")
    print("Size: about {:,} tokens".format(tokens))
    if compact and tokens > 20000:
        print("Warning: ChatGPT Free holds about 27,000 tokens in total, so this leaves little room for the reply.")
    if copy_to_clipboard(text):
        print("Copied to the clipboard. " + step)
    else:
        print("Saved to {} (copying to the clipboard works on a Mac only). {}".format(path.relative_to(ROOT), step))


def re_review():
    rules = dict(split_sections(read(MASTER))[1])[REVIEW_HEADING]
    work = ask_work()
    text = "F. Re-review my revised work. " + rules
    if work:
        text += "\n\n# Revised work\n\n" + work
    step = "Paste into the original review chat." + ("" if work else " Attach or paste the revision there.")
    print("\nMeeting: F, re-review")
    save_prompt(text, step)


def start():
    all_cards = cards()
    keys = list(PANELS)
    task = ask("What are you reviewing?", [TASKS[k] for k in keys] + [
        "Something else: I will pick the members", "F. Re-review revised work in the same chat"], shortcut="F")
    if task == len(keys) + 1:
        return re_review()
    key = keys[task] if task < len(keys) else None
    if key:
        title, members = PANELS[key]
    else:
        title, members = "Custom panel", ask_members()
    suggested = DEFAULT_PRESENTER.get(key, "Analyst")
    personas = list(PRESENTERS)
    persona = personas[ask("Who presents your side?", ["{}: {}".format(k, v) for k, v in PRESENTERS.items()],
                           default=personas.index(suggested))]
    if persona == "Sponsor CFO":
        members = [m for m in members if m != "sponsor_cfo"]
    ai = ask("Which AI will you paste into?", AIS)
    if key == "contract":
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
        if key:
            text += " Core check: " + TASK_CHECKS[key]
        if work:
            text += "\n\nMy work:\n\n" + work
        step = "Open a chat in your Jury project and paste. " + (
            "Your work is included." if work else "Then paste your work underneath.")
    else:
        text = panel_text(title, members, ai == 2, persona, task=key, meeting=letter)
        text += "\n# The analyst's setup\n\nThe analyst has already chosen the meeting: {}, {}. ".format(letter, meeting_name)
        text += "Setup is done, so ask no setup questions. "
        if work:
            text += "Their work is below. Run the meeting now.\n\n# The analyst's work\n\n" + work + "\n"
        else:
            text += "Their work comes in their next message. Reply with one short line saying you are ready, and nothing else.\n"
        step = "Open a new chat with web search on and paste. " + (
            "Your work is included." if work else "Send it, then paste your work in the next message.")

    print("\nMembers: " + names)
    print("Meeting: {}, {}".format(letter, meeting_name))
    print("Presenter: " + persona)
    save_prompt(text, step, ai == 2)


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
