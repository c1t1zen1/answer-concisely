"""Generate every delivery file from src/ so the instruction text exists in one place.

usage:
  python3 scripts/build.py          write the generated files and dist/ archives
  python3 scripts/build.py --check  exit 1 if any generated file is out of date (for CI)

Sources:
  src/instruction.txt  the current session rule (see BENCHMARK.md for the tested v2.0 wording)
  src/reminder.txt     the per-prompt reminder ("Answer concisely.")

plugins/answer-concisely/ is the version for the Claude plugin directory, which accepts no hooks,
scripts or force-for-plugin from unverified publishers: its output style and skill are generated here; its README.md and
.claude-plugin/plugin.json are written by hand.
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTRUCTION = (ROOT / "src/instruction.txt").read_text().strip()
REMINDER = (ROOT / "src/reminder.txt").read_text().strip()
VERSION = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]

# The hook text goes inside a double-quoted echo, which must behave the same in sh, Git Bash and PowerShell.
for text in (INSTRUCTION, REMINDER):
    bad = set(text) & set('"$`\\\n!')
    assert not bad, f"characters unsafe inside a double-quoted echo: {bad}"

SKILL_DESCRIPTION = (
    "Shorter, clearer answers in plain sentences, without caveman-speak. Use whenever the user asks for "
    "concise, brief, short, terse or to-the-point answers, says \"tl;dr\", \"too long\", \"less verbose\", "
    "\"fewer tokens\" or \"save tokens\", or complains that replies are padded or wordy."
)

FILES = {
    "hooks/hooks.json": json.dumps({
        "description": "Answer Concisely: the session rule at session start, a short reminder with each prompt.",
        "hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": f'echo "{INSTRUCTION}"'}]}],
            "UserPromptSubmit": [{"hooks": [{"type": "command", "command": f'echo "{REMINDER}"'}]}],
        },
    }, indent=2) + "\n",
    "skills/answer-concisely/SKILL.md": (
        f"---\nname: answer-concisely\ndescription: {SKILL_DESCRIPTION}\n---\n\n"
        "Follow this in every reply for the rest of the conversation, until the user asks for something different:\n\n"
        f"{INSTRUCTION}\n"
    ),
    "rules/AGENTS.md": f"## Answer concisely\n\n{INSTRUCTION}\n",
    # Claude plugin directory version: no hooks, scripts or force-for-plugin from unverified publishers,
    # so the rule ships as an output style the user selects, plus the skill.
    "plugins/answer-concisely/output-styles/answer-concisely.md": (
        "---\nname: Answer Concisely\ndescription: Shorter, clearer answers in plain sentences\n"
        f"keep-coding-instructions: true\n---\n\n{INSTRUCTION}\n"
    ),
    "plugins/answer-concisely/LICENSE": (ROOT / "LICENSE").read_text(),
    "rules/answer-concisely.mdc": f"---\ndescription: Answer concisely\nalwaysApply: true\n---\n\n{INSTRUCTION}\n",
}


FILES["plugins/answer-concisely/skills/answer-concisely/SKILL.md"] = FILES["skills/answer-concisely/SKILL.md"]
FILES["SKILL.md"] = FILES["skills/answer-concisely/SKILL.md"]
COPIES = {"plugins/answer-concisely/.claude-plugin/icon.png": "assets/icon.png"}


def openai_manifest():
    m = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    m.pop("network", None)  # a Claude Code field the OpenAI directory doesn't know
    m["keywords"] = ["concise", "brevity", "tokens", "writing"]
    m["description"] = (
        "Shorter, clearer answers in plain sentences, without caveman-speak. Ask for concise answers or "
        "invoke the skill, and replies stay short for the rest of the chat: the cause and the fix, any "
        "warning you need, full detail when you ask for it."
    )
    return json.dumps(m, indent=2) + "\n"


def build_openai_zip(path):
    """Skills-only package for platform.openai.com/plugins: no hooks, no marketplace manifest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        top = "answer-concisely/"
        z.writestr(top + ".claude-plugin/plugin.json", openai_manifest())
        z.writestr(top + "skills/answer-concisely/SKILL.md", FILES["skills/answer-concisely/SKILL.md"])
        for extra in ("LICENSE", "assets/icon.png", "assets/icon.svg"):
            if (ROOT / extra).exists():
                z.write(ROOT / extra, top + extra)


def main():
    check = "--check" in sys.argv
    stale = []
    for rel, content in FILES.items():
        p = ROOT / rel
        if check:
            if not p.exists() or p.read_text() != content:
                stale.append(rel)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
    for dst, src in COPIES.items():
        p = ROOT / dst
        if check:
            if not p.exists() or p.read_bytes() != (ROOT / src).read_bytes():
                stale.append(dst)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((ROOT / src).read_bytes())
    if check:
        if stale:
            print("out of date:", ", ".join(stale))
            sys.exit(1)
        print("all generated files match src/")
        return
    build_openai_zip(ROOT / f"dist/answer-concisely-openai-{VERSION}.zip")
    try:
        import tiktoken
        enc = tiktoken.get_encoding("o200k_base")
        print(f"session rule: {len(enc.encode(INSTRUCTION))} tokens; reminder: {len(enc.encode(REMINDER))} tokens (o200k_base)")
    except ImportError:
        pass
    print("wrote", ", ".join(FILES), "and dist/")


if __name__ == "__main__":
    main()
