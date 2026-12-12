---
name: wordpress-theme-self-check
description: Audit WordPress themes before submission to the WordPress.org Theme Directory, address reviewer feedback, and rebuild release ZIPs. Combine static checks, Theme Check, and hands-on WordPress testing. Exclude ordinary post publishing and plugin directory submissions.
---

# WordPress Theme Self-Check

Prepare a release package with evidence a reviewer can verify. No check guarantees approval. Audit by default and edit the theme only when the user requests fixes. Uploading a ZIP, replying to a reviewer, and deploying a demo site each require authorization for that action.

## Establish the scope

- Locate the theme directory, release ZIP, current version, theme type (classic, block, or child), and existing review tickets. Check the working tree and preserve unrelated changes. Package only the theme, excluding the surrounding SaaS repository.
- Read the latest reviewer feedback and local records. For each comment, record the original wording, current implementation, verification steps, evidence, and conclusion. If the theme already meets a request, show the evidence and avoid duplicate code.
- Check the current [requirements](https://make.wordpress.org/themes/handbook/review/required/), [recommendations](https://make.wordpress.org/themes/handbook/review/recommended/), and [upload form](https://wordpress.org/themes/upload/). Record the date. If offline, mark the rules as unverified. Treat past thresholds and individual reviewer preferences as historical context.
- Use the [manual review checklist](references/review-checklist.md) for a full audit. Consult the [review lessons](references/review-lessons.md) for similar rejections or a stalled two-factor authentication prompt.

## Run local checks and verify fixes

1. Run the read-only preflight against the prepared release directory. Replace `<SKILL_DIR>` with the installed skill directory. Omit `--zip` until the archive exists. Write the report outside the theme.

   ```bash
   python3 <SKILL_DIR>/scripts/preflight.py /absolute/path/to/theme \
     --zip /absolute/path/to/theme-version.zip \
     --output /absolute/path/to/preflight.json
   ```

   The script checks package structure, metadata, screenshot dimensions, and file consistency. It runs no PHP, makes no network requests, and cannot establish licensing rights. A result of `static_status=pass` still requires Theme Check and hands-on testing. The script does not perform a full security audit.
2. Check the syntax of the actual PHP, JavaScript, and JSON files with available project tools. Record any unavailable checks. Follow mandatory project build instructions. Avoid adding unrelated SaaS build dependencies for a standalone PHP theme.
3. Install **the theme extracted from the final ZIP** in a disposable WordPress instance, such as a local installation, a container, or WordPress Playground. Use an isolated browser unless the user's signed-in Chrome session is needed. A static HTML simulation cannot validate WordPress behavior.
4. Record the actual WordPress, PHP, and Theme Check versions. Enable debug logging and import the official [Theme Unit Test](https://make.wordpress.org/themes/handbook/review/theme-unit-test/) data and menus. Exercise key paths on the latest stable release and the minimum supported versions. Report any untested minimums. Set `Tested up to` only to a version actually tested.
5. Run the current official Theme Check. Treat REQUIRED findings as blockers and investigate each WARNING. When fixes are in scope, resolve blockers and genuine issues. Document false positives with source and runtime evidence. Never remove scanner keywords to conceal a defect. Report RECOMMENDED and INFO separately. Leave an optional Theme URI blank if no genuine page exists.
6. Test signed-in and signed-out sessions on mobile and desktop. Check initial and scrolled layouts, nested menus, keyboard access, Customizer preview, saving and reloading, Reading settings, inner pages, and empty and error states. Apply project design standards to UI changes, retest fixes, and capture fresh screenshots.
7. Review all user-facing PHP and JavaScript strings, text domains, and extraction results. This workflow requires a bundled POT file for release readiness, especially when the reviewer requests one. Wrapping strings in gettext calls alone cannot establish coverage. Prefer the official [make-pot command](https://developer.wordpress.org/cli/commands/i18n/make-pot/).

   ```bash
   wp i18n make-pot /absolute/path/to/theme /absolute/path/to/theme/languages/theme-slug.pot --domain=theme-slug
   ```

   Verify homepage defaults, decorative footer text, placeholders, translator comments, and overall coverage. Validate the format with gettext tools when available. Document missing tools and avoid claiming complete extraction based on regular expressions alone.

## Package and report

- Bump the version only when fixes change the theme. Synchronize the readme stable tag, translation template, and related release metadata. Never resubmit the same or a lower version. Keep `Tested up to` tied to test results.
- Use one top-level theme directory matching the slug and Text Domain. Exclude development artifacts, system files, credentials, and test fixtures. Record the ZIP's SHA-256, file count, and size.
- Rerun preflight, Theme Check, and regression tests for the fixes against the final ZIP. If the theme changes afterward, rebuild and repeat affected checks before uploading.
- Report the version, environment, date of the rules check, disposition of each review item, automated results, browser evidence, unverified items, outstanding recommendations, ZIP path, and SHA-256. Mark the release **Not ready** if required issues remain or core functionality lacks verification. Show gaps even when individual tools pass.

## Submit only when requested

- Use the user's signed-in Chrome session. Verify the account, ZIP filename, and version. Complete the current declarations only when supported by evidence. Verify provenance and rights before declaring any third-party asset original or GPL-compatible.
- Let the user complete two-factor authentication. Never handle biometrics, change security settings, or collect credentials. If a prompt stalls, follow the [recovery steps](references/review-lessons.md) before retrying.
- Report the furthest verified milestone. Distinguish local checks, server-side scan, new ticket, manual approval, and public listing.
- Confirm a public listing only after opening the public detail page, checking the version, and verifying the download. A receipt or a ticket marked `new` or `reviewing` only establishes submission or review progress. Share the new ticket URL, actual status, and fresh screenshots. For a separately authorized demo deployment, verify the live homepage and each change in production.
- Close test browsers and servers you started. Preserve the user's normal Chrome session. Keep only task tabs needed for deliverables or pending user action.
