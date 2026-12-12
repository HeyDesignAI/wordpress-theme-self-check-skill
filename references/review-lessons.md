# Lessons from the HeyDesign Infinite review

These historical examples illustrate specific review risks. Check current official requirements separately. Keep this project's branding, paths, versions, and CSS fixes out of unrelated themes.

## What each review revealed

| Version | Source | Findings and follow-up |
|---|---|---|
| 1.1.13 | [#291155](https://themes.trac.wordpress.org/ticket/291155) | Check screenshot dimensions and licensing, skip-link behavior, real nested menus on mobile, translations of default text, missing fonts, and a 404 at the optional Theme URI. |
| 1.1.14 | [#294117](https://themes.trac.wordpress.org/ticket/294117#comment:2) | The automated scan passed. Manual review still found mobile toolbar overlap, four custom textareas, ineffective background settings, untranslated footer text, and a malformed readme copyright notice. |
| 1.1.15 | [#297594](https://themes.trac.wordpress.org/ticket/297594#comment:2) | The reviewer required a POT file and consistent SPDX identifiers. Recommendations included checking `content_width`, compatibility guards, and empty social link defaults. Existing image, feed, and block support needed evidence rather than duplicate code. |
| 1.1.16 | [#301272](https://themes.trac.wordpress.org/ticket/301272), [public listing](https://wordpress.org/themes/heydesign-infinite/) | Submitted on 2026-11-20. The user confirmed publication on 2026-12-12. That day's search result for the official UK English directory showed version 1.1.16, updated 2026-12-08. This outcome cannot guarantee future approval. |

The original workspace may still contain review reports under `wordpress-themes/` for versions `heydesign-infinite-1.1.14-review.md`, `heydesign-infinite-1.1.15-review.md`, and `heydesign-infinite-1.1.16-review.md`. Use them where available. Other projects need no such files.

## Recover from a stalled two-factor prompt

1. Read the current page. WordPress.org may request verification both at sign-in and again on final upload. A signed-in account alone does not establish receipt.
2. Check Chrome's native UI for a Touch ID or passkey prompt. A visible Retry button does not prove that the system prompt opened. If the ordinary page click fails to trigger it, use the documented native UI controls to click once. Let the user complete authentication. Never operate biometrics or change or disable two-factor authentication.
3. When the user confirms verification, first look for a success receipt or a new ticket. If the dialog remains open, inspect visible errors and the normal UI state. Avoid assumptions about cookies and never read or modify authentication storage.
4. Before any retry, verify the version, selected ZIP, and existing receipts or tickets to avoid duplicate submissions. Upload only the authorized package. A request to upload does not authorize sending a message to reviewers.
5. In this case verification succeeded but the iframe dialog stayed open. With no receipt or ticket present, closing it normally, confirming the original ZIP was still selected, and clicking Upload once let the server complete verification and create a ticket. Use only the normal form controls. If verification recurs or an error appears, stop retrying, describe the blocker, and let the user complete the required step.
6. Save screenshots and links for the server-side pass and new ticket. A ticket marked `new` or `reviewing` is still awaiting a manual decision. Verify the public listing, version, and download separately.

## Report only what the evidence supports

- Example report — “Local Theme Check passed. I verified the mobile menu and background settings after saving. I haven't tested the minimum PHP version, so that compatibility claim remains unverified.”
- Avoid promising approval based on a count such as 4,818 successful checks. Counts vary by version.
- Describe an accepted upload as a submission. Report publication only after verifying the public directory.
