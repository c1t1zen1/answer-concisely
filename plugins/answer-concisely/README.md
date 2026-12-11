# Answer Concisely

Shorter, clearer answers in plain sentences. Concise, not caveman.

In Claude Code, run `/output-style` and pick **Answer Concisely**. The output style then adds this rule to every request:

> Answer concisely. Answer only what was asked, including the cause and fix or next step it calls for: no unrequested background, side cases, examples or follow-up offers. Keep any warning or safer option the user needs, and give full detail when asked. Leave out anything you aren't sure is true.

Replies keep the cause, the fix and any warning you need, and leave out padding. Ask for more detail and you get it in full.

The plugin also includes the answer-concisely skill, which applies the same rule in Claude chat and Cowork when you ask for concise answers.

## What to know

- Nothing changes until you pick the output style. While it is selected, it replaces any other output style, and Claude Code's built-in coding instructions stay in place.
- To go back to your usual replies, pick another style with `/output-style`.
- The plugin is two Markdown files and an icon. It has no hooks or scripts, makes no network requests and collects no data.

## Results

In blind-graded tests on Opus 5.5, this rule made replies about two-thirds shorter than Claude Code's defaults: 247 tokens per chat answer, against 700. That is about 30% shorter than Claude Code's built-in Concise style (352). Graders scored the replies clearer than caveman's (4.97 against 4.70 out of 5), with as many checks passed or more. Caveman's replies were somewhat shorter, at 214 tokens.

The rule and the Concise style were both given as session instructions in these tests. This output-style delivery was not benchmarked separately.

The version on GitHub adds a five-token reminder with each prompt, which needs hooks. In the final test, its replies were as short as caveman's or shorter, on average, on Opus, Sonnet and Haiku. The full results, raw data and that version are at https://github.com/c1t1zen1/answer-concisely.

## Credits

The core idea, "answer only what was asked", comes from the per-turn reminder in caveman by Julius Brussee. Answer Concisely is not affiliated with or endorsed by caveman.
