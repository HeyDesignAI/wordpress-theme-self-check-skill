# WordPress Theme Self-Check

An agent skill by [HeyDesign AI](https://heydesign.ai) for preparing classic, block, and child themes for the WordPress.org Theme Directory.

Use it with any agent that supports the [Agent Skills](https://agentskills.io/) format, or [run the Python checker directly](#run-the-preflight-check-from-a-terminal). You can also follow [our submission checklist](#our-submission-checklist) on your own.

## Quick install

With Node.js, npm, and Git installed, run this command from your project root. Keep the skill outside the folder you package for WordPress.org.

```bash
npx skills add HeyDesignAI/wordpress-theme-self-check-skill
```

If prompted, select your agent and installation scope. Look for `wordpress-theme-self-check` in the installation summary, then [try an audit](#use-the-skill). See the [Skills CLI guide](https://github.com/vercel-labs/skills) for installation options.

<details>
<summary>Manual installation with Git</summary>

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

</details>

## Why we built it

WordPress.org reviewers sent [HeyDesign Infinite](https://wordpress.org/themes/heydesign-infinite/) back to us three times. Each time, we fixed the reported problems and missed something else.

Take the mobile menu. Version 1.1.14 passed the automated scan, and the menu looked fine when we were signed out. Signing in exposed the problem. The WordPress admin toolbar overlapped the navigation on small screens. Now we check the header before and after scrolling in both login states.

| Submission | What we missed | What we check now |
| --- | --- | --- |
| [1.1.13](https://themes.trac.wordpress.org/ticket/291155) | A font file was missing, the Theme URI returned 404, and the skip link needed work. | Check local assets, open the links in the theme headers, and verify where keyboard focus lands. |
| [1.1.14](https://themes.trac.wordpress.org/ticket/294117#comment:2) | Some background controls had no visible effect, and footer text was missing from translations. | Save settings, reload the public page, and inspect translated defaults. |
| [1.1.15](https://themes.trac.wordpress.org/ticket/297594#comment:2) | The release lacked a translation template and used inconsistent license identifiers. | Inspect the translation template (POT) inside the ZIP and compare the license fields in `style.css` and `readme.txt`. |

[Version 1.1.16](https://themes.trac.wordpress.org/ticket/301272) made it into the directory. We turned those review comments into checks we can repeat on every release. You can read the [review notes](references/review-lessons.md) or use the checklist below on your own theme.

## Our submission checklist

We run the checks in three stages. The first runs offline. The other two need a working WordPress site and a person or agent to inspect the results. Check the [current WordPress.org requirements](https://make.wordpress.org/themes/handbook/review/required/) before each submission.

### 1. Check the release files

Run the [Python preflight checker](scripts/preflight.py) on the prepared directory and the exact ZIP you plan to upload. It uses the Python 3.9+ standard library and never executes theme PHP.

- [ ] Check the required theme headers, version numbers, text domain, and readme stable tag. Confirm the entry templates fit a classic, block, or child theme.
- [ ] Check screenshot dimensions and aspect ratio. Resolve local CSS font and image references and flag external resources for review.
- [ ] Look for the copyright notice, license text, and a nonempty `languages/<slug>.pot`. Verify their contents in the next stage.
- [ ] Confirm the ZIP has one root folder matching the slug. Check for duplicate entries, unsafe paths, symlinks, and unexpected files.
- [ ] Compare the packaged files byte for byte with the release directory. Record the ZIP size, file count, and SHA-256 hash.

### 2. Inspect the theme and its content

- [ ] Confirm the name and slug are available. Open the Theme URI if present. Check that the screenshot shows the actual theme.
- [ ] Verify rights and credits for every bundled font, image, icon, video, and screenshot asset. Compare the license declarations with the rights you can document.
- [ ] Check translations in PHP and JavaScript, including default copy, footer text, accessibility labels, and placeholders. Regenerate the POT and inspect its entries.
- [ ] Check WordPress hooks, compatibility with the minimum supported versions, and how settings handle permissions, validation, and output escaping.
- [ ] Install the final ZIP on a disposable WordPress site. Run [Theme Check](https://wordpress.org/plugins/theme-check/), resolve required findings, and investigate each warning. Track recommendations separately.

### 3. Test what visitors and site owners see

- [ ] Test desktop and mobile, signed in and signed out. Check the header before and after scrolling. Open a three-level menu with touch and keyboard.
- [ ] Confirm that the skip link moves focus into the main content and Escape returns focus to the menu toggle. Check zoom, RTL layouts, and reduced motion.
- [ ] Change a background or logo in the Customizer or Site Editor. Save, reload, and check both the homepage and an inner page. Clear the setting and check again.
- [ ] Test a fresh site without demo media or menus. Verify that empty social links stay hidden. Switch between latest posts and a static homepage.
- [ ] Import [Theme Unit Test data](https://make.wordpress.org/themes/handbook/review/theme-unit-test/). Exercise long titles, archives, pagination, comments, empty searches, and 404 pages. Inspect debug logs, browser errors, and failed requests.

If you change the theme, rebuild the ZIP and repeat the affected checks. For each item, record **Pass**, **Fail**, **Unverified**, or **Not applicable** with a reason. Include the environment versions, screenshots, and steps to reproduce failures. For resubmissions, connect each reviewer comment to a fix and a retest. Use the [full checklist and report template](references/review-checklist.md) to document the results.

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
