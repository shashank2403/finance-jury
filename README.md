# FinanceJury

Version 1.1. See [CHANGELOG.md](CHANGELOG.md) for release history.

A review jury for your own analysis, run inside a free or low-cost AI chat.

You give the AI your view on a news item, a company, a deal, a financial model or a pitch deck. It checks the facts on the web, holds a simulated meeting between the jury members (real investors and thinkers, project finance job roles, or a mix), writes the meeting as a raw transcript, and reports where they agree, where they split, what to fix first and the questions you could not answer.

The jury critiques and asks. It does not redo your work, and it does not flatter you.

The pack is plain Markdown plus one small Python script. Nothing is installed.

## Contents

- [Is this the right tool?](#is-this-the-right-tool)
- [What to give the AI](#what-to-give-the-ai)
- [Requirements](#requirements)
- [Setup](#setup)
- [Usage](#usage)
- [Building your own panel](#building-your-own-panel)
- [Why the files are split this way](#why-the-files-are-split-this-way)
- [The bench](#the-bench)
- [Changing the pack](#changing-the-pack)
- [Updating](#updating)
- [Troubleshooting](#troubleshooting)
- [Known limitations](#known-limitations)
- [Project files](#project-files)
- [Contributing](#contributing)
- [License](#license)

## Is this the right tool?

### Litmus test

Use the jury when all three answers are yes:

1. **Can you state your view in one sentence?** "Recommend we bid at Rs 3.15", "this IPO is cheap", "lend on a bullet". The jury needs a position to attack. A topic with no view gets a lecture, not a review.
2. **Could you be wrong in a way that costs money or credibility?** A credit note, a bid, a team note, an investment view. If being wrong costs nothing, a normal chat is faster.
3. **Does the answer depend on assumptions someone could check or argue with?** Numbers, contract terms, policy, market data, a counterparty. If the only question is a fact or a formula, ask it directly.

### Good uses

- Before sending a practice credit note, model summary or IC memo to a senior. Run a standard review or credit committee and fix what they find first.
- A thesis you want to publish to your team. Run attack mode.
- Before committing to a deal or a long-dated view. Run a pre-mortem.
- A news story you have an opinion on (policy change, auction result, rate move). Run a standard review with the policy_news panel.
- A startup or new-technology pitch deck. Run the pitch_deck panel.
- After a senior's feedback, to see which other objections are coming.

### Not worth it

- Fact lookups ("what is the repo rate", "what did SECI's last auction clear at"). Ask a chat or search directly.
- Excel mechanics, formulas or model building. The jury does not build or fix models.
- Writing or polishing prose.
- An idea with no numbers yet. Write the one-sentence view and the three numbers it rests on first.
- Anything confidential: live client deals, employer models, term sheets, names. Use public or practice material only.
- Every small task. A full meeting is about 3,000 words to read. Save it for work where a second view changes the answer.

### Which meeting

| Meeting | Use it when |
|---|---|
| A: standard review | The default. You want the full critique. |
| B: pre-mortem | You are about to commit. The meeting is set three years later, the deal failed, and the members fight over why. |
| C: attack | You have a thesis or a note and want it broken before others see it. |
| D: credit committee | A lender's decision on a practice credit note or model: approve, approve with conditions, or decline. |
| E: document review | You have contract clauses (PPA, term sheet, LC, loan). The jury says what each gives you, who carries the risk and what to ask to change. Paste key clauses or attach the file to the AI. Practice and public documents only; not legal advice. |
| Re-review | Return to the same chat with revised work. The jury checks each earlier finding and flags new issues separately. |

## What to give the AI

The easiest way is the [`jury`](#the-quick-way-jury) command, which picks and copies the right file for you. The table shows what it chooses.

| You use | Give it | Size | Who picks the panel |
|---|---|---|---|
| Claude (free or paid) | A Claude Project with `dist/claude_project/` set up once | About 28,600 tokens, cached by Claude | The AI, from all 22 members, after asking you |
| Claude, one-off chat | Attach `dist/JURY_FULL.md` | About 28,600 tokens per chat | The AI, from all 22 members |
| ChatGPT Go or Plus | Paste one file from `dist/panels/` | About 11,000 tokens | You, by choosing the file |
| ChatGPT Go or Plus, Thinking model | `dist/JURY_FULL.md` also fits | About 28,600 tokens | The AI |
| ChatGPT Free | Paste one file from `dist/compact/` | About 6,500 tokens | You, by choosing the file |
| Any other AI chat | A file from `dist/panels/`, or `dist/compact/` if its limits are small | 6,500 to 11,000 tokens | You |

Exact sizes are in [`dist/SIZES.md`](dist/SIZES.md). A token is roughly three quarters of a word.

Claude Projects are the best route: every member is available, the AI chooses the panel, and Claude caches project files so they count less against your usage limit each time you reuse them ([Anthropic, usage limit best practices](https://support.claude.com/en/articles/9797557-usage-limit-best-practices)). The free plan allowed five projects in December 2026.

Preset panels hold four or five members. Compact presets keep only selected sections of the basic facts for each task. The compact files also drop each card's blind spots, clashes and sources, and use a shorter master prompt. In an earlier side-by-side test on the same model summary, the compact file found the same main problems as the full pack. The compact result is in [`sample_runs/`](sample_runs/sample_model_review_chatgpt_free.md).

## Requirements

- A Claude account (free works) or a ChatGPT account, with web search switched on. Without search the jury marks needed figures "check" instead of looking them up.
- Python 3.8 or later, only to build your own panels or rebuild after edits. macOS offers to install it the first time you run `python3`.
- Git, only to keep the pack under version control. macOS offers to install it the first time you run `git`.
- Terminal steps below run inside the pack folder. To get there, open Terminal (Applications > Utilities), type `cd` followed by a space, drag the `FinanceJury` folder onto the window, and press Return. Running `ls` should list `README.md` and `dist`.

## Setup

### Option 1: Claude Project (recommended)

Setup takes about 5 minutes, once.

1. Open [claude.ai](https://claude.ai) and choose Projects, then New project. Name it `Jury`.
2. Open `dist/claude_project/INSTRUCTIONS.md`, copy all of it, and paste it into the project's instructions.
3. Add `dist/claude_project/KNOWLEDGE.md` to the project's files.
4. Start a new chat inside the project. Check that web search is on in the chat's tools menu.
5. Paste your work, or type `start`.

To check, the first reply asks three questions: real people, job roles or a mix; which meeting; and whether you pick the members.

If the instructions box will not take the whole text, upload `INSTRUCTIONS.md` as a project file as well, and put this one line in the instructions box instead: `Follow INSTRUCTIONS.md in the project files exactly for every chat.`

### Option 2: ChatGPT Go or Plus

1. Choose a panel file from `dist/panels/` (see [Usage](#usage) for which).
2. Copy its text. On a Mac, Terminal can do it in one line from inside the pack folder (see [Requirements](#requirements)): `pbcopy < dist/panels/pf_model.md`
3. Open a new chat with search on, paste, then paste your work in the same message.

Paste the text rather than attaching the file, so the whole file is read.

The first reply asks only which meeting you want, because the file fixes the panel.

### Option 3: ChatGPT Free

Same as option 2, with a file from `dist/compact/`. For example: `pbcopy < dist/compact/pf_model.md`

ChatGPT Free has a small chat window (27,000 tokens on GPT Instant, December 2026). One meeting plus a short follow-up fits. If ChatGPT says the message is too long, send the file first and your work in a second message. For another round on a new topic, start a new chat.

### Option 4: Claude without a Project, or another AI

Attach `dist/JURY_FULL.md` in Claude, or paste a panel file into any other AI chat. Everything else works as above.

### Optional: Keep the pack under Git

Create an empty repository on GitHub without a README. In Terminal, inside the pack folder, run these lines with the repository URL in place of `<repo-url>`. Skip the two `git config` lines if Git is already set up on this Mac.

```sh
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git init
git add .
git commit -m "FinanceJury 1.1"
git branch -M main
git remote add origin <repo-url>
git push -u origin main
```

When `git push` asks for a password, paste a GitHub personal access token, not your GitHub password. macOS Keychain remembers it after the first push.

`.gitignore` keeps macOS `.DS_Store` files, zips, build leftovers and your own custom panels (`dist/custom/`) out of the repository. The ready-made files in `dist/` are committed, so a fresh clone works without running Python. Nothing in the pack is confidential, so a public or a private repository both work.

## Usage

### The quick way: `jury`

`jury` is a terminal command that asks a few questions, builds the right prompt for your AI and copies it to the clipboard, so you never choose a file yourself.

**Already have the `jury` command?** Keep using it. No shell configuration or PATH changes are needed when updating the pack. The command can run from any directory and uses the latest files in the pack folder.

**One-time setup on a Mac.** Open Terminal inside the pack folder (see [Requirements](#requirements)). First check the name is free: type `which jury`. If it prints nothing, run these two lines:

```sh
echo "alias jury='python3 \"$(pwd)/build_pack.py\"'" >> ~/.zshrc
source ~/.zshrc
```

If you move the pack folder later, update the existing alias in `~/.zshrc` to the new location. Without the alias, either `python3 build_pack.py` or `python3 build_pack.py start` launches the same menu from inside the pack folder.

**For a new review**, type `jury` in Terminal.

1. Choose a task or select option 9 to pick your own members by number or name.
2. Choose the Presenter. Enter accepts the suggested persona.
3. Choose Claude Project, ChatGPT Go or Plus, or ChatGPT Free.
4. Choose a meeting (A to E by number). The contract task selects document review automatically.
5. Press Enter to attach the work in chat, type `c` for clipboard text, or give a text file path.

**For revised work**, type `jury` and select option 10 at the **first** question. Supply the revision as in step 5. Paste the short prompt into the original conversation so the jury can see the previous review. No panel selection or saved review history is needed.

Paste with Cmd+V.

- **Claude Project:** it copies one line such as `C, A, members: Howard Marks, Ashneer Grover`, which answers the setup questions, followed by your work if you gave it. Your Project instructions must already be set up.
- **ChatGPT Go, Plus or Free:** it copies the panel with the task check and only the chosen meeting rules, so the AI asks nothing and starts as soon as it has your work. If you did not include your work, the AI replies with one line saying it is ready, and you paste your work next.
- **Excel models:** `jury` reads text only. Select the key inputs and outputs in Excel, copy them (Excel puts them on the clipboard as text) and use `c`. Formulas and sheet structure do not come through, so for a formula check give the Excel file to the AI itself.
- It also prints the prompt's size and warns when it is too big for ChatGPT Free.

### What to paste

- **News or a company:** the article or your notes, plus your view and why.
- **A model:** the key inputs and outputs as text: assumptions, capex, generation, debt terms, DSCRs, IRRs. Upload the workbook instead only if your AI reads Excel files.
- **A deck:** the text, or the PDF if your AI reads it.
- **Always** end with your view in one or two sentences, for example "My view: strong project, recommend proceeding to bid."

### Answering the setup questions

Short answers work: `C, A, you pick` means a mix, standard review, and the AI picks the panel. `you decide` works for any question. You can name members: `A, B, members: Rajan, Carney, Buffett`.

### Which panel file

| File | For | Members |
|---|---|---|
| `pf_model` | A project finance model | Credit officer, technical adviser, model auditor, Howard Marks, Sumant Sinha |
| `credit_committee` | A lender's decision | Credit officer, technical adviser, DISCOM risk specialist, rating analyst |
| `company` | An Indian renewables company or IPO | Aswath Damodaran, Sumant Sinha, Ashneer Grover, Michael Burry, rating analyst |
| `pitch_deck` | A startup or new-technology deck | Ashneer Grover, Peter Thiel, Jigar Shah, Nikhil Kamath, Nassim Taleb |
| `policy_news` | Policy or macro news | Raghuram Rajan, Mark Carney, Donald Trump, Howard Marks, DISCOM risk specialist |
| `premortem` | Before committing to a deal | Nassim Taleb, Michael Burry, DISCOM risk specialist, technical adviser, Sumant Sinha |
| `contract` | A PPA, term sheet, LC or loan clause (document review) | Lenders' counsel, credit officer, DISCOM risk specialist, rating analyst |
| `tech_energy` | Storage, new energy technology, power demand | Elon Musk, Bill Gates, Warren Buffett, Michael Burry, technical adviser |

### What you get back

1. The panel and why each member is there.
2. A line on what the jury could verify, then dated evidence (E1, E2...) and arithmetic checks (C1, C2...). Searches cover outside facts that could change the verdict. A check of internal arithmetic alone needs no search.
3. The meeting as a transcript, labelled as simulated.
4. The report includes consensus, genuine splits or a minority view if any, verdicts, questions and gaps. Fix first ranks up to five findings by severity. Each row gives the finding and next check, type, severity and confidence. A serious concern can still have weak evidence.

### Who answers the jury

A Presenter, played by the AI, argues your side so the meeting reads as a real conversation. The jury members argue with each other first and turn to the presenter when they are stuck or need your reasoning. It defends with reasoning and market practice, concedes when a point lands, and does not invent facts about your deal. When a case turns on a number nobody has, a member works out a rough figure and states the assumptions. The report lists what is still open ("For you to answer") and what was assumed or proposed for you: check both. `jury` suggests a persona (press Enter to accept): Analyst (model, company, news), Deal lead (pre-mortem, new technology), Sponsor CFO (credit committee, contract) or Founder (pitch deck). The personas are in `PRESENTER.md`.

### Carrying on

Reply with answers to the questions. The same members react and update their views, and you get a new report. They move only on evidence: "my senior likes it" changes nothing. If a reply stops after the meeting, type `report`.

When you change the work, ask for `Re-review` in the original chat and attach or paste the revision. The jury checks each prior finding against evidence, keeps the same panel and distinguishes remaining issues from new ones. If the earlier review is missing, return to the chat that contains it.

### Try this

| Paste | Expect |
|---|---|
| A practice model summary with debt sized on P50 and no curtailment | The technical adviser and credit officer press on P90 and grid access. The model auditor checks whether your outputs follow from your inputs. |
| A bullet loan request from a pre-revenue startup | Grover asks who pays. Marks asks where the bullet repayment comes from. Most verdicts are no. |
| "Banks should lend more to renewables" with the policy_news panel in pre-mortem | Causes of failure ranked, each with the early warning sign. |
| A follow-up that only says "you're too harsh" | No member moves, and the report says your reply added no evidence. |

## Building your own panel

From inside the pack folder:

```sh
python3 build_pack.py list
python3 build_pack.py panel 3 grover marks 14 credit
python3 build_pack.py panel --compact 3 grover marks 14 credit
```

`list` prints every member with a number. Give members by number, by first or last name (`nikhil`, `kamath`, `credit`, `cfo`, `discom`), or any mix. Pick 2 to 7, and include at least one sceptic (Burry, Taleb, Grover, Marks) so the panel argues.

The panel is written to `dist/custom/` and, on a Mac, copied to the clipboard, ready to paste. `--compact` makes the small version for ChatGPT Free. [`jury`](#the-quick-way-jury) does the same with questions instead of arguments, and also fixes the meeting type.

## Why the files are split this way

Each AI chat has a limit on how much text it holds, and the pack has to sit inside it with your work, the search results and a 3,000-word reply.

- The full pack (master prompt, bench, basic facts and 22 cards) is about 28,600 tokens. Claude holds it easily, and a Claude Project caches it, so the cost per chat drops.
- ChatGPT's windows are smaller: 27,000 tokens on Free and 54,000 on Go and Plus for GPT Instant (OpenAI pricing page, December 2026). The full pack would fill most of the Free window before you type anything.
- Panel files carry only the selected members and omit panel setup, saving about 60%.
- Compact files also cut each card to the parts that drive the meeting (worldview, what they go after, how they talk, positions, what they would look up) and use a shorter master prompt, which saves about 75%.
- Live figures are searched during the meeting instead of stored, so the pack does not grow with data that goes stale.

## The bench

**Real people (15):** Howard Marks, Michael Burry, Warren Buffett, Aswath Damodaran, Nassim Taleb, Raghuram Rajan, Sumant Sinha, Nikhil Kamath, Ashneer Grover, Peter Thiel, Bill Gates, Mark Carney, Jigar Shah, Elon Musk, Donald Trump.

**Job roles (7):** lenders' counsel (contract clauses), credit officer (including lenders' counsel checks), technical adviser, rating analyst, DISCOM risk specialist, model auditor, sponsor CFO (including what an InvIT or fund buyer pays for).

[`BENCH.md`](BENCH.md) gives each member's lens and what they are best on. In a Claude Project you can also ask for someone not on the bench. The AI researches them first and tells you their card is lighter than the others.

Each member is as blunt or as courteous as their public record shows. Grover, Taleb, Musk, Burry and Trump can be cutting. Marks, Buffett, Rajan and Damodaran stay polite, but a polite no is still a no.

## Changing the pack

1. Edit the source files: `01_MASTER_PROMPT.md`, `01_MASTER_PROMPT_COMPACT.md`, `BENCH.md`, `BASIC_FACTS.md` or a card in `cards/`. Never edit files in `dist/`; the build overwrites them.
2. Run `python3 build_pack.py build`. It rebuilds the shared files in `dist/` and prints the sizes. Personal prompts in `dist/custom/` are left alone.
3. If you use a Claude Project, upload the new `KNOWLEDGE.md` (and paste the new `INSTRUCTIONS.md` if the master prompt changed).
4. Commit the change if you use Git.

[`AI_GUIDE.md`](AI_GUIDE.md) has the card templates and the rules for adding or removing a member. Give it to any AI you ask to make a change.

## Updating

- **From GitHub:** run `git pull` inside the pack folder. If the master prompt or cards changed, update your Claude Project as in step 3 above.
- **From a new zip:** replace the folder. Your own panels in `dist/custom/` are not in the zip, so copy them across if you want them.
- **Basic facts:** `BASIC_FACTS.md` was compiled in December 2026. Its stable rules change rarely, and the jury refreshes any number a verdict depends on by search. Update the sheet when a rule in it changes (for example a new ALMM list or duty rate).

## Troubleshooting

| Problem | Fix |
|---|---|
| The first reply starts the meeting without asking the setup questions | Your message already answered them, or the instructions were not loaded. In a Claude Project, check the instructions box is filled. |
| The AI asks you to paste card files | It chose a member whose card is not in this chat. Use the Claude Project, or build a panel with that member. |
| ChatGPT says the message is too long | Use the compact file, or send the file and your work as two messages. |
| ChatGPT stops mid-meeting or forgets the rules after a few rounds | The chat window is full. Start a new chat with the same file and paste a short summary of the last report. |
| Evidence table shows "check" everywhere | Web search is off. Turn it on and ask again. |
| Members praise the work or all agree | Ask "rerun with the candour rules in the master prompt". Report it as an issue if it happens often. |
| A figure in the evidence table looks wrong | Open its source link. Rows marked "secondary" come from blogs or aggregators. |

## Known limitations

- **The meeting is a simulation.** The words are invented. The views come from each person's public record as of December 2026. Warren Buffett died on 1 December 2026 and is played as he spoke while alive. Mark Carney's positions move with his role as prime minister.
- **Search quality varies.** The jury can only argue from what search finds. Check sources before using a figure in real work.
- **It does not compute your model.** Arithmetic checks show where your numbers contradict each other. They are not a corrected model.
- **Compact cards drop blind spots and clash notes,** so members are less likely to bring up their own past mistakes or known disagreements with each other.
- **Free plans run out.** A meeting can use several searches and a long reply. On free plans, expect a few meetings per session.
- **Confidential material.** Do not paste live client, deal or employer information into a free AI tool. Every report repeats this.

## Project files

| File | Purpose |
|---|---|
| [`01_MASTER_PROMPT.md`](01_MASTER_PROMPT.md) | All behaviour: setup questions, panel rules, evidence step, meeting, candour, report, modes, writing rules |
| [`01_MASTER_PROMPT_COMPACT.md`](01_MASTER_PROMPT_COMPACT.md) | The same rules in about a third of the words, for compact files |
| [`BENCH.md`](BENCH.md) | Every member's lens and best use, plus the ready-made panels |
| [`BASIC_FACTS.md`](BASIC_FACTS.md) | Stable basics of Indian power and project finance, US basics, and where to search first |
| `cards/people/`, `cards/roles/` | One card per member |
| [`build_pack.py`](build_pack.py) | Builds everything in `dist/`, and custom panels |
| `dist/` | Generated paste files. Do not edit |
| `card_sources/` | The notes each card was written from, with sources. Never pasted into chats |
| `sample_runs/` | Three finished meetings, so you can see what good output looks like |
| [`AI_GUIDE.md`](AI_GUIDE.md) | How the pack works, for an AI asked to change it |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history |
| [`LICENSE`](LICENSE) | MIT License |
| `.gitignore` | Keeps `.DS_Store` files, zips, build leftovers and `dist/custom/` out of Git |

## Contributing

The most useful changes are corrections to a card (a position with a better source, or a newer statement) and new members with a properly sourced card. Follow the templates in [AI_GUIDE.md](AI_GUIDE.md), run `python3 build_pack.py build`, and keep the rules against invented quotes and invented numbers.

## License

[MIT](LICENSE). The cards summarise public statements by real people, with sources. The people named are not affiliated with this pack and have not endorsed it.
