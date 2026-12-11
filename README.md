# Answer concisely.

Shorter, clearer answers in plain sentences. Concise, not caveman.

![Benchmark: Answer Concisely adds 68 instruction tokens on the first prompt, against caveman's 1,218. Average Opus chat answer: 240 tokens, against 253 for caveman and 709 with no instruction. On Sonnet: 177 against 206. On Haiku: 173 against 180.](assets/hero-light.png)

## The whole instruction

This is everything the plugin adds. At session start:

> Answer concisely. Answer only what was asked, including the cause and fix or next step it calls for: no unrequested background, side cases, examples or follow-up offers. Keep any warning or safer option the user needs, and give full detail when asked. Leave out anything you aren't sure is true.

And with each prompt:

> Answer concisely.

That is 63 tokens once and 5 per prompt. Caveman adds 1,128 once and 90 per prompt.

## What it looks like

> Is `rm -rf $DIR/` safe in my bash script?

With no instruction, Opus 5.5 answered in **460 tokens**, with four bold headings, three code blocks, a one-line aside about a Steam bug and a closing tip. Caveman's answer was **140 tokens**. Answer Concisely's was **125**:

> No. Two problems:
>
> - If `DIR` is unset or empty, the command becomes `rm -rf /`.
> - Because it's unquoted, a value with spaces or glob characters (`*`, `?`) gets split or expanded, so it can delete the wrong paths.
>
> Safer:
>
> ```bash
> rm -rf -- "${DIR:?DIR is not set}/"
> ```
>
> `${DIR:?...}` stops the script with an error if `DIR` is unset or empty. The quotes keep the path as one argument, and `--` stops a value starting with `-` from being read as an option.

All three replies come from the benchmark and are in [`benchmark/results/heldout3/rm-rf-unset-var.jsonl`](benchmark/results/heldout3/rm-rf-unset-var.jsonl).

## Install

**Claude Code** (always on):

```
claude plugin marketplace add c1t1zen1/answer-concisely
claude plugin install answer-concisely@answer-concisely
```

The [`plugins/answer-concisely`](plugins/answer-concisely/) folder holds the version submitted to the Claude plugin directory, which doesn't accept hooks from unverified publishers. It carries the same rule as an output style you pick with `/output-style`, plus the skill, without the per-prompt reminder.

**Other agents.** Add the rule to the file your agent reads on every request:

| Agent | Where the rule goes |
|---|---|
| Codex, Cursor, GitHub Copilot, Devin Local (formerly Windsurf), OpenCode, Cline | Paste [`rules/AGENTS.md`](rules/AGENTS.md) into your `AGENTS.md` |
| Cursor (rule file) | Copy [`rules/answer-concisely.mdc`](rules/answer-concisely.mdc) to `.cursor/rules/` |
| Gemini CLI, Antigravity CLI | Paste [`rules/AGENTS.md`](rules/AGENTS.md) into `GEMINI.md` |
| GitHub Copilot (repo instructions) | Paste [`rules/AGENTS.md`](rules/AGENTS.md) into `.github/copilot-instructions.md` |

**As a skill** in any agent that reads `SKILL.md` folders:

```
npx skills add c1t1zen1/answer-concisely
```

A skill loads when you ask for concise answers, not on every request. For always-on behavior, use a rule file above.

These hosts get the session rule without the per-prompt reminder. On the 12 development questions used to choose v2.0, Opus replies averaged 248 tokens with the rule alone and 177 with the reminder added. The rule alone was not run on the final test (see [BENCHMARK.md](BENCHMARK.md)).

## Results

The final test used ten new chat questions written after the instruction was frozen, plus two coding tasks reused from earlier rounds, and graders who saw the replies unlabeled. In short:

- **As short as caveman or shorter**, on average, on Opus 5.5, Sonnet and Haiku: 5%, 14% and 4% shorter on chat answers, and 23%, 14% and 11% on coding replies (two tasks). The Opus and Haiku margins are small, and no per-question split is statistically significant.
- **Two-thirds shorter than no instruction**: 240 against 709 tokens per Opus chat answer.
- **No loss on checks**: 158 of 160 passed, against 151 of 160 for caveman. Every hidden test passed in every arm.
- **Clearer**: blind graders scored clarity higher on all three models.

Caveman still scored slightly better on length fit, and on Opus graders flagged 2 errors in Answer Concisely runs against none for caveman. [BENCHMARK.md](BENCHMARK.md) has the full tables and per-question win counts, and links the raw data.

## Using it

- **Need more detail?** Ask for it. The rule says to give full detail when asked.
- **Turn it off:** `claude plugin disable answer-concisely`, or remove the rule from your agent's file.
- **Privacy:** the plugin's hooks print two fixed lines of text. Nothing is installed, downloaded or sent anywhere.

## How it's built

The instruction lives in [`src/`](src/). [`scripts/build.py`](scripts/build.py) generates the hooks, the skill and the rule files from it, so every copy matches; `python3 scripts/build.py --check` verifies that.

## Credits

The core idea, "answer only what was asked", comes from the per-turn reminder in [caveman](https://github.com/JuliusBrussee/caveman) by Julius Brussee. Caveman's own write-ups made it easy to see which part does the work.

Answer Concisely is not affiliated with or endorsed by caveman. "Caveman" is a trademark of Julius Brussee and is used here only to name the project compared against.

## License

MIT
