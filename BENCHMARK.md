# Answer Concisely v2.0 vs caveman

Measured December 1, 2026. Raw replies, every check and every blind grade are in [`benchmark/`](benchmark/). `python3 benchmark/summarize.py` recomputes the per-arm tables; every other figure comes from the same raw files.

## Verdict

On ten new chat questions written after the instruction was frozen, plus two coding tasks reused from earlier rounds, Answer Concisely v2.0 gave **replies as short as caveman's or shorter, on average, on all three models tested**, with **equal or more checks passed** and **higher clarity scores**. It loads **68 tokens** of instructions on the first prompt instead of caveman's **1,218**.

It does not beat caveman on everything:

- Graders gave caveman slightly better right-length scores on every model.
- On Opus, graders flagged an error in 2 Answer Concisely runs and in 0 caveman runs.
- The length margins are small on Opus (5%) and Haiku (4%), and Answer Concisely was shorter on only 5 of 9 Opus chat questions.

## The final test (v2.0 as shipped)

Ten new chat questions, none of them seen while the instruction was being written, and two coding tasks reused from earlier held-out sets. Opus ran each question twice with caveman and with Answer Concisely, and once with no instruction; Sonnet and Haiku ran each question once.

| Model | Arm | Chat reply, mean tokens | Coding reply, mean tokens | Checks passed | Runs with a flagged error | Clarity (1–5) | Right length (1–5) |
|---|---|---:|---:|---:|---:|---:|---:|
| Opus 5.5 | No instruction | 709 | 328 | 37/40 | 2 of 12 | 4.83 | 4.00 |
| Opus 5.5 | caveman | 253 | 197 | 78/80 | **0 of 24** | 4.79 | **4.92** |
| Opus 5.5 | **Answer Concisely** | **240** | **152** | 78/80 | 2 of 24 | **5.00** | 4.88 |
| Sonnet | caveman | 206 | 107 | 37/40 | 3 of 12 | 4.75 | **4.83** |
| Sonnet | **Answer Concisely** | **177** | **92** | **40/40** | **0 of 12** | **4.92** | 4.75 |
| Haiku | caveman | 180 | 111 | 36/40 | 1 of 12 | 4.42 | **4.42** |
| Haiku | **Answer Concisely** | **173** | **98** | **40/40** | **0 of 12** | **4.75** | 4.33 |

All three models together: 158 of 160 checks passed against caveman's 151; 2 of 48 runs with a flagged error against caveman's 4; mean clarity 4.92 against 4.69; mean right-length 4.71 against 4.77.

### What these results support

- **As short as caveman or shorter, on average, on every model tested.** Chat replies were 5% shorter on Opus, 14% on Sonnet and 4% on Haiku; coding replies, from two tasks, were 23%, 14% and 11% shorter. These are averages: a per-question bootstrap 95% interval for the chat difference includes zero on every model.
- **About two-thirds shorter than no instruction.** On Opus, chat replies averaged 240 tokens against 709 (66% shorter). Caveman's were 64% shorter.
- **No loss on checks.** Every hidden test passed in every run of every arm. Answer Concisely passed all 80 checks on Sonnet and Haiku; caveman missed 3 and 4.
- **Clearer replies.** Blind graders scored clarity higher for Answer Concisely on all three models.
- **A much smaller footprint.** 63 tokens at session start plus a 5-token reminder with each prompt, against caveman's 1,128 plus 90 per prompt.

### What they do not support

- **"Shorter on every question" or "significantly shorter."** Per chat question, Answer Concisely was shorter on 5 of 9 on Opus, 6 of 9 on Sonnet and 6 of 8 on Haiku (the JSON-only question tied on every model, and Haiku also tied on the Postgres question). None of these splits is statistically significant (sign test p = 1.00, 0.51, 0.29).
- **"Fewer errors on every model."** On Opus, graders flagged 2 Answer Concisely runs and no caveman runs: one overgeneralized nginx-in-Docker tip, and one Dockerfile example that copies wheels in one layer and deletes them in a later one, which saves no space.
- **"Better length fit."** Right-length scores were slightly lower on every model (by 0.04 to 0.08). Graders gave two Answer Concisely replies a 3 for right length: Sonnet's answer to a beginner's explicit request for detail ("brief for a detailed request") and a Haiku `chmod` answer ("thin": no commands for the rest of the site).
- **Large samples.** These are 108 graded runs. Differences of a few tokens or a tenth of a point are within run-to-run noise.

## Where caveman still wins

- Right-length scores, by a small margin on every model.
- Fewest flagged errors on Opus in the final test.
- On held-out set 2, before the per-prompt reminder was added, caveman's chat replies were shorter on all three models (see below). On set 2's questions, adding the reminder closed that gap on Opus and Haiku (Sonnet was not rerun), so hosts without per-prompt hooks likely get a weaker version of Answer Concisely.

## How v2.0 was built

v1.0 was the bare line "Answer concisely." It lost to caveman on chat length and on flagged errors in its own benchmark ([v1 results](benchmark/v1/)), though on held-out set 1 it was shorter than caveman on Opus. Caveman's own evaluation and outside tests pointed to one sentence in caveman's per-turn reminder, "Answer only what was asked", as the part that does most of the work. v2.0 keeps that idea and writes it in plain sentences, with explicit protections for the things a terse answer tends to drop.

Each candidate was tuned on development questions, then checked on chat questions it had never seen. Set 2's chat questions were later reused as development questions to choose v2.0, and the two coding tasks recur across sets. The raw data for every row below is in `benchmark/results/` (the development screen is `dev-screen7`).

| Stage | Instruction | Opus chat tokens (AC vs caveman) | What it showed |
|---|---|---:|---|
| Held-out set 1 (14 cases) | v2 candidate, 43 tokens | 208 vs 366 | Much shorter, but it dropped fixes, safer alternatives and requested detail on several questions. |
| Held-out set 2 (15 cases) | v3 text (the current session rule), no reminder | 247 vs 214 | Fixed the dropped content and scored higher on clarity, but caveman's chat replies were shorter on all three models. |
| Development screen on set 2's 12 chat questions | v3 text + per-prompt "Answer concisely." | 177 vs 232 | New runs for the candidates; the caveman and v3 replies are set 2's first runs, regraded alongside them. Adding the reminder cut Opus replies from 248 to 177 tokens and passed as many checks as caveman or more on Opus and Haiku. This became v2.0. |
| Held-out set 3 (10 new chat questions + 2 reused coding tasks) | v2.0 as shipped | 240 vs 253 | The final test above. |

Held-out sets 1 and 2 also included Claude Code's built-in **Concise output style** on Opus. Its chat replies averaged 499 tokens on set 1 and 352 on set 2: longer than caveman and every Answer Concisely candidate, though with good clarity (4.93 and 4.80). It was delivered as session text, not through Claude Code's output-style mechanism, which replaces part of the system prompt.

## Setup

- **Models.** Claude Opus 5.5, plus the models behind Claude Code's `sonnet` and `haiku` aliases on December 1, 2026.
- **Isolation.** Each run was a separate Claude Code agent with identical framing; only the instruction changed. Runs worked in opaque folders, so no path revealed the arm. The session rule arrived as session-level instructions and the reminder alongside the prompt, mirroring how the plugin's two hooks deliver them.
- **Arms.**
  - *Answer Concisely v2.0*: [`src/instruction.txt`](src/instruction.txt) at session start, [`src/reminder.txt`](src/reminder.txt) with each prompt.
  - *caveman (as installed)*: caveman's full skill body (1,128 tokens) at session start plus its per-turn reminder (90 tokens). The text is identical to caveman v5.1.0, current on December 1, 2026.
  - *No instruction*: nothing added.
- **Cases.** The final set had ten new chat questions: debugging (nginx 502, Postgres connection limits, Docker image size), a floating-point question, two safety questions (`chmod 777`, `rm -rf $DIR/`), an "explain in detail" request from a beginner, a question in German, a JSON-only extraction and an email to a landlord. It also had two coding tasks with hidden tests, reused from earlier sets: `csv-quoted-fields` from set 2 and `debug-flag-env` from sets 1 and 2. Prompts and statements are in [`benchmark/cases/`](benchmark/cases/).
- **Scoring.**
  - Reply length is counted with tiktoken `o200k_base`, the tokenizer caveman's README uses.
  - Scripts ran the hidden tests and checked that each project's original tests were kept and still passed.
  - One blind grader per case saw that case's replies shuffled and unlabeled. It checked each statement, scored clarity and right length from 1 to 5, and listed any errors.

## Limitations

- Small samples: one or two runs per question per model.
- Graders were Claude models and may share the tested models' blind spots.
- "Blind" means unlabeled and shuffled. Caveman's clipped style is recognizable, and graders' notes sometimes mention it, which can affect clarity scores.
- Answers were written to a file by an agent, not shown in an interactive session, and turns were single-shot. Long sessions, where caveman's compliance is reported to fade, were not tested.
- Token counts use an OpenAI tokenizer for comparability with caveman's published numbers; Claude's tokenizer gives different absolute counts.
- The plugin's hooks were checked under `sh` and `bash`. The Windows PowerShell fallback (used only when Git Bash is missing) was not run.

## Reproduce

```
python3 benchmark/summarize.py heldout3
```

- `benchmark/results/<set>/<case>.jsonl` has one row per graded run: the reply, its token count, every check with its evidence, and the grader's scores and notes.
- `benchmark/instructions/<set>.json` has the exact text each arm received.
- `benchmark/tasks/` has the coding projects and hidden tests.
