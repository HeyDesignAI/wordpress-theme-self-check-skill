# WordPress Theme Self-Check

An agent skill by [HeyDesign AI](https://heydesign.ai) for preparing classic, block, and child themes for the WordPress.org Theme Directory.

Use it with any agent that supports the [Agent Skills](https://agentskills.io/) format, or [run the Python checker directly](#run-the-preflight-check-from-a-terminal). You can also follow the [manual review checklist](references/review-checklist.md) on your own.

The checker can catch a stale ZIP or a missing font file. The hands-on review covers issues that only show up in WordPress, such as a mobile menu overlapping the admin toolbar.

## What it checks

| Area | What you can verify |
| --- | --- |
| Release files | Theme headers, entry templates, readme version, screenshot dimensions, local CSS assets, and the ZIP's directory structure |
| Package integrity | A byte-for-byte comparison of the ZIP and the prepared theme directory, plus the archive's SHA-256 hash |
| Manual review | Keyboard navigation, nested menus, mobile layouts, Customizer settings, and how pages behave with real WordPress content |
| Licensing and translations | Asset sources, copyright notices, text domains, and coverage of the bundled translation template (POT) |
| Reviewer feedback | Each reported issue, the relevant code, how to reproduce it, and evidence that a fix works |

The [Python checker](scripts/preflight.py) runs offline with Python 3.9+ and the standard library. It never executes theme PHP. For a full review, use a disposable WordPress installation, a browser, and the [Theme Check plugin](https://wordpress.org/plugins/theme-check/). The report should identify any checks that could not run.

## Install the skill

Clone the repository into your agent's skills directory. Name the folder `wordpress-theme-self-check` to match the name in [SKILL.md](SKILL.md). Keep the `scripts/` and `references/` directories alongside it.

Choose the command for your tool. These examples install the skill for your user account on macOS, Linux, or WSL.

**[Claude Code](https://code.claude.com/docs/en/skills)**

```bash
mkdir -p "$HOME/.claude/skills"
git clone https://github.com/HeyDesignAI/wordpress-theme-self-check-skill.git "$HOME/.claude/skills/wordpress-theme-self-check"
```

**[Codex CLI](https://developers.openai.com/codex/skills/)**

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/HeyDesignAI/wordpress-theme-self-check-skill.git "$HOME/.agents/skills/wordpress-theme-self-check"
```

**Other compatible agents** can use the same files. Follow your tool's instructions for importing a local skill folder or selecting its skills directory. If the agent cannot run scripts, run the checker yourself and share the relevant findings.

## Use the skill

Open your theme project and select `wordpress-theme-self-check` in your agent. For example, type `/wordpress-theme-self-check` in Claude Code or `$wordpress-theme-self-check` in Codex CLI. Then try one of these prompts with your own paths.

**Before submitting**

```text
Audit ./dist/my-theme and ./dist/my-theme.zip. Leave the files unchanged.
Separate blockers from recommendations and list anything you could not verify.
```

**After reviewer feedback**

```text
Address the feedback below.
Reproduce each issue, fix confirmed problems, rebuild the ZIP,
and show the retest results. Stop before uploading.

[Paste the reviewer's comments here.]
```

The skill defaults to an audit. It only edits files when asked. Uploading a theme, replying to a reviewer, or deploying a demo each requires separate authorization.

## Run the preflight check from a terminal

You only need Python 3.9+ and a copy of this repository. If you skipped the agent setup, run the following command from your project root to keep the checker outside the theme package.

```bash
git clone https://github.com/HeyDesignAI/wordpress-theme-self-check-skill.git ./tools/wordpress-theme-self-check
```

Run the check from the project root. If you already installed the skill, replace `./tools/wordpress-theme-self-check` with its installation path. Keep the ZIP and JSON report outside the theme directory.

```bash
python3 ./tools/wordpress-theme-self-check/scripts/preflight.py \
  ./dist/my-theme \
  --zip ./dist/my-theme.zip \
  --output ./preflight.json
```

Omit `--zip` if you have not built the archive yet. The checker prints JSON to the terminal. The optional `--output` flag saves a copy. Reports include local paths, so review them before sharing.

- **Exit 1** means the check failed. Look at `findings` for the cause. For example, `ZIP_SOURCE_PARITY` flags a file that is missing, extra, or different. Check which copy is correct, rebuild the ZIP, and rerun the command.
- **Exit 0** means the static checks passed. Review any findings marked `review`. The script always returns `review_status: "not_assessed"` because it cannot verify runtime behavior or grant WordPress.org approval.

## Before you upload

Install the final ZIP in a clean WordPress instance and follow the [manual review checklist](references/review-checklist.md). The [HeyDesign Infinite review history](references/review-lessons.md) shows which issues surfaced during human review after automated checks passed. Check the [current WordPress.org requirements](https://make.wordpress.org/themes/handbook/review/required/) for each release.
