# Manual review checklist

Use this checklist alongside the preflight script. Record **Pass**, **Not applicable** (with a reason), **Fail**, or **Unverified** for each item and attach concrete evidence. A checked box alone proves nothing. Recheck thresholds against the official sources in [SKILL.md](../SKILL.md) for each submission.

## Metadata, licensing, and assets

- Check for name and slug conflicts, including names claimed by another author. Check parent dependencies and account for files a child theme inherits.
- Compare the actual minimum WordPress and PHP versions, tested version, license, and stable release with the corresponding fields in `style.css` and `readme.txt`. Prefer a precise SPDX identifier such as `GPL-2.0-or-later` when accurate. Never relabel a license just to clear a warning.
- In the readme, place the theme name, year, rights holder, and license together. For example, write `Example Theme, Copyright 2026 Example Author` followed by a line stating that the theme is distributed under GNU GPL v2 or later. Verify the year, author, and asset licenses before using this wording.
- Inventory the source, license, and modifications for theme code, fonts, images, videos, icons, and assets visible in screenshots. Include required license texts. Document copyright for original CSS and SVG artwork too. Mentioning a trademark does not grant distribution rights to third-party assets.
- Use a genuine theme capture named `screenshot.png` or `screenshot.jpg` in the theme root. Check for a 4:3 ratio and dimensions up to 1200 × 900 pixels. Avoid stretching the image. Recheck dimensions and appearance after compression. Distinguish size warnings from blockers. Exclude WordPress logos, promotional copy, and images of unknown origin.
- Resolve each local CSS font and image reference to an actual file. Browser fallback can conceal a missing Helvetica file or another broken `@font-face` reference. Check external requests against current privacy requirements. Avoid adding remote fonts, CDN dependencies, or tracking by default.
- The Theme URI is optional. If present, it should lead to a working page about the theme. For a 404, first distinguish a broken metadata link from a missing site route. Fix a metadata error at its source without changing the main site's 404 handling.
- Keep theme author credit distinct from the site owner's copyright. Check the number, destinations, and presentation of credit links against current directory rules. Preserve the requested anchor text and avoid adding extra SEO links.

## Translations and defaults

- Check gettext coverage for templates, Customizer defaults, footers, decorative text, ARIA labels, JavaScript button states, and sentences containing variables. Match the text domain to the slug and supply translator comments where placeholders need context.
- Match the POT to the final version. Check homepage title defaults and extractable headers such as the license and description. Verify actual entries. File presence, an empty template, or a historical count such as 88 strings cannot establish coverage.
- Leave social profile URLs empty by default. Verify that each button appears when a real profile is saved and disappears when cleared. Avoid using platform homepages such as linkedin.com or x.com as default profiles.
- Test with no images, videos, or menus, a long site name, an empty description, and very few posts. The homepage should work without demo content or remote video.

## Mobile navigation and accessibility

- Test the homepage and inner pages with a real three-level menu and the official deeply nested test menu. Parent links should navigate independently of submenu toggles. Users must be able to operate the menu without hovering.
- Verify Tab order, Enter and Space activation, Escape to close and return focus, visible focus indicators, ARIA states, touch and mouse input, viewport changes, and dismissal by clicking outside.
- Reach the skip link before the main navigation and confirm that it becomes visible on focus. Activating it must move **keyboard focus** into the main content. Scrolling alone is insufficient. Keep core UI, including the signed-in admin toolbar, visible.
- Test signed-in and signed-out mobile and desktop sessions at the top of the page, partway down, with the menu open, and on inner pages. For sticky headers, consider 320, 390, 600/601, 782/783, 1100, and 1440 px alongside the theme's own breakpoints. Use these as regression cases without imposing a particular layout.
- On small screens the core toolbar may scroll away while the theme header stays fixed. A zero offset can cause initial overlap, while a constant 46 px offset can leave a gap after scrolling. Measure the rendered positions before choosing a fix. Avoid changing core or hiding the toolbar.
- Check navigation, primary actions, and content with JavaScript disabled, reduced motion, 200% zoom, long words, RTL, and supported locales. Check for clipping even if `overflow-x: hidden` removes the scrollbar.

## Customizer, editing, and content ownership

- Count **theme-defined** textarea controls registered at runtime. Exclude core Additional CSS and widget editors. One reviewer limited this theme to three custom textareas. Check current rules before applying that historical limit elsewhere.
- Avoid disguising a fourth long-form editor as a single-line input. Use single-line text for titles and the page or block editor for body content. Preserve valid user settings and avoid migrating or overwriting live content.
- For each option, preview it, save it, reload, and verify the public page. Calls to `add_theme_support` or `add_control` alone cannot prove the option works. Check capabilities, nonces, sanitization, and escaping, accounting for URLs, text, and integers separately.
- Test background colors, image positioning, tiling, cover behavior, header images, custom logos, and hidden or cleared states. Only expose controls for supported features. Check whether fixed CSS values, `theme.json`, or absolutely positioned layers obscure the core background.
- Check body text, links, and fields on light and dark backgrounds. Test inner pages as well as the homepage for disappearing white text. Inspect contrast against the actual background images.
- Test the latest posts, a static homepage, and a designated posts page under Settings → Reading. Verify that page content renders, the editor broadly matches the frontend, and switching themes preserves user content. For block themes, test the Site Editor and Global Styles. The absence of the Customizer alone is acceptable.

## Templates, code, and runtime

- Exercise the homepage, pages, single posts, archives, searches with and without results, 404 pages, pagination, comments, threaded replies, and widgets if supported. Use long titles, tables, images, alignments, and nested content from the official Theme Unit Test data.
- Inspect real calls and placement for `wp_head`, `wp_footer`, `wp_body_open`, `body_class`, `post_class`, `wp_link_pages`, language attributes, title support, and feeds. Names appearing only in comments do not count.
- Distinguish requirements from recommendations when checking classic theme `content_width`, block styles and patterns, image, background and header support, widget areas, and caption and alignment CSS. Document existing support and avoid adding unused features solely to satisfy recommendations.
- Compare newer APIs with the declared minimum version. Raise the minimum to reflect actual support or guard calls where compatibility is needed. Verify that guards leave core functionality available.
- Inspect `WP_DEBUG` logs, the browser console, and failed resource requests. Run formatting checks and PHPCS with WPThemeReview when available. Record unavailable checks. Exclude test tooling from the ZIP.

## Minimum review report

| Reviewer feedback or risk | Current evidence | Action and expected behavior | Actual result | Status |
|---|---|---|---|---|
| Mobile toolbar overlap | Source location or screenshot | Sign in and verify header clearance before and after scrolling | Record measured positions and screenshots | Pass / Fail / Unverified |

Include environment versions, the date rules were checked, raw Theme Check output, remaining recommendations, desktop and mobile screenshots, untested items, and the final ZIP path, version, and SHA-256. Derive check counts, screenshot sizes, and test data counts from this run.
