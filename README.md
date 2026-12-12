# WordPress Theme Self-Check

A Codex skill by [HeyDesign AI](https://heydesign.ai) for preparing classic, block, and child themes for the WordPress.org Theme Directory.

Use it before your first submission or when a reviewer sends a theme back. It helps you catch problems such as a ZIP that still contains yesterday's code, a missing font that browser fallback hides, or a mobile menu that overlaps the WordPress toolbar.

## What it checks

| Area | What you can verify |
| --- | --- |
| Release files | Theme headers, entry templates, readme version, screenshot dimensions, local CSS assets, and the ZIP's directory structure |
| Package integrity | A byte-for-byte comparison of the ZIP and the prepared theme directory, plus the archive's SHA-256 hash |
| Manual review | Keyboard navigation, nested menus, mobile layouts, Customizer settings, and how pages behave with real WordPress content |
| Licensing and translations | Asset sources, copyright notices, text domains, and coverage of the bundled translation template (POT) |
| Reviewer feedback | Each reported issue, the relevant code, how to reproduce it, and evidence that a fix works |

The [Python checker](scripts/preflight.py) runs offline with Python 3.9+ and the standard library. It never executes theme PHP. For a full review, give Codex access to a disposable WordPress installation, a browser, and the [Theme Check plugin](https://wordpress.org/plugins/theme-check/). The report should identify any checks that could not run.

## Install in Codex

With Git installed, run these commands in a macOS, Linux, or WSL terminal to make the skill available across projects.

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/HeyDesignAI/wordpress-theme-self-check-skill.git "$HOME/.agents/skills/wordpress-theme-self-check"
```

The repository name ends in `-skill`. The installed folder and [skill name](SKILL.md) are both `wordpress-theme-self-check`. In Codex CLI, run `/skills` to find it. If it does not appear, restart Codex. See the [Codex skills guide](https://developers.openai.com/codex/skills/) for other installation locations.

## Use it in Codex

Open your theme project and paste one of the following prompts. Replace the example paths with your own.

**Before submitting**

```text
Use $wordpress-theme-self-check to audit ./dist/my-theme and
./dist/my-theme.zip. Separate blockers from recommendations and
list anything you could not verify. Leave the files unchanged.
```

**After reviewer feedback**

```text
Use $wordpress-theme-self-check to address the feedback below.
Reproduce each issue, fix confirmed problems, rebuild the ZIP,
and show the retest results. Stop before uploading.

[Paste the reviewer's comments here.]
```

The skill defaults to an audit. It only edits files when asked. Uploading a theme, replying to a reviewer, or deploying a demo each requires separate authorization.

## Run the preflight check from a terminal

You can also use the checker without Codex. From your project root, point it at the directory you intend to package. Keep the ZIP and JSON report outside that directory.

```bash
python3 "$HOME/.agents/skills/wordpress-theme-self-check/scripts/preflight.py" \
  ./dist/my-theme \
  --zip ./dist/my-theme.zip \
  --output ./preflight.json
```

Omit `--zip` if you have not built the archive yet. The checker prints JSON to the terminal. The optional `--output` flag saves a copy. Reports include local paths, so review them before sharing.

- **Exit 1** means the check failed. Look at `findings` for the cause. For example, `ZIP_SOURCE_PARITY` flags a file that is missing, extra, or different. Check which copy is correct, rebuild the ZIP, and rerun the command.
- **Exit 0** means the static checks passed. Review any findings marked `review`. The script always returns `review_status: "not_assessed"` because it cannot verify runtime behavior or grant WordPress.org approval.

## Before you upload

Install the final ZIP in a clean WordPress instance and follow the [manual review checklist](references/review-checklist.md). The [HeyDesign Infinite review history](references/review-lessons.md) shows which issues surfaced during human review after automated checks passed. Check the [current WordPress.org requirements](https://make.wordpress.org/themes/handbook/review/required/) for each release.
