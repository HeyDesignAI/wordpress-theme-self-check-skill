#!/usr/bin/env python3
"""Self-tests of the preflight helper; no WordPress execution or network access."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).with_name('preflight.py')


class PreflightTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.theme = self.base / 'example-theme'
        self.theme.mkdir()
        (self.theme / 'style.css').write_text('''/*
Theme Name: Example Theme
Author: Example Author
Description: Example release fixture.
Version: 1.0.0
Requires at least: 6.6
Tested up to: 7.1
Requires PHP: 7.4
License: GPL-2.0-or-later
License URI: https://www.gnu.org/licenses/gpl-2.0.html
Text Domain: example-theme
*/
''')
        (self.theme / 'index.php').write_text('<?php // Fixture, not executed.\n')
        (self.theme / 'readme.txt').write_text('=== Example Theme ===\nStable tag: 1.0.0\nLicense: GPL-2.0-or-later\n\nCopyright 2026 Example Author\nGPL-2.0-or-later\n')
        (self.theme / 'license.txt').write_text('GPL license fixture, not for distribution.')
        (self.theme / 'languages').mkdir()
        (self.theme / 'languages/example-theme.pot').write_text('msgid "Example"\nmsgstr ""\n')

    def invoke(self, archive=None, output=None):
        cmd = [sys.executable, str(SCRIPT), str(self.theme)]
        if archive:
            cmd += ['--zip', str(archive)]
        if output:
            cmd += ['--output', str(output)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout)

    def archive(self):
        archive = self.base / 'example-theme.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for file in self.theme.rglob('*'):
                if file.is_file():
                    z.write(file, file.relative_to(self.base))
        return archive

    def codes(self, report):
        return {item['code'] for item in report['findings']}

    def test_valid_archive_never_claims_manual_approval(self):
        code, result = self.invoke(self.archive())
        self.assertEqual(code, 0)
        self.assertEqual(result['static_status'], 'pass')
        self.assertEqual(result['review_status'], 'not_assessed')

    def test_changed_source_rejects_stale_zip(self):
        archive = self.archive()
        (self.theme / 'index.php').write_text('<?php echo "changed";')
        code, result = self.invoke(archive)
        self.assertEqual(code, 1)
        self.assertIn('ZIP_SOURCE_PARITY', self.codes(result))

    def test_missing_readme(self):
        (self.theme / 'readme.txt').unlink()
        code, result = self.invoke()
        self.assertEqual(code, 1)
        self.assertIn('MISSING_README', self.codes(result))

    def test_wrong_screenshot_dimensions(self):
        # Header-only dimension fixture: the helper does not decode image pixels.
        (self.theme / 'screenshot.png').write_bytes(b'\x89PNG\r\n\x1a\n' + b'\x00\x00\x00\rIHDR' + struct.pack('>II', 1411, 1115))
        code, result = self.invoke()
        self.assertEqual(code, 1)
        self.assertIn('SCREENSHOT_DIMENSIONS', self.codes(result))

    def test_missing_css_font(self):
        with (self.theme / 'style.css').open('a') as f:
            f.write("@font-face{font-family:Example;src:url('missing.woff2')}")
        code, result = self.invoke()
        self.assertEqual(code, 1)
        self.assertIn('MISSING_CSS_ASSET', self.codes(result))

    def test_zip_traversal_not_extracted(self):
        archive = self.archive()
        with zipfile.ZipFile(archive, 'a') as z:
            z.writestr('../escape.php', '<?php')
        code, result = self.invoke(archive)
        self.assertEqual(code, 1)
        self.assertIn('INVALID_ZIP_ROOT_OR_PATH', self.codes(result))
        self.assertFalse((self.base / 'escape.php').exists())

    def test_translation_review_gap_is_not_hidden(self):
        (self.theme / 'languages/example-theme.pot').unlink()
        code, result = self.invoke()
        self.assertEqual(code, 0)
        self.assertIn('POT_NOT_FOUND', self.codes(result))
        self.assertEqual(result['review_status'], 'not_assessed')

    def test_block_theme_does_not_require_php_entry(self):
        (self.theme / 'index.php').unlink()
        (self.theme / 'templates').mkdir()
        (self.theme / 'templates/index.html').write_text('<!-- wp:post-content /-->')
        (self.theme / 'theme.json').write_text('{"version": 3}')
        self.assertEqual(self.invoke()[0], 0)

    def test_child_theme_may_inherit_entry(self):
        (self.theme / 'index.php').unlink()
        p = self.theme / 'style.css'
        p.write_text(p.read_text().replace('Theme Name:', 'Template: example-parent\nTheme Name:'))
        self.assertEqual(self.invoke()[0], 0)

    def test_report_cannot_overwrite_theme(self):
        style = self.theme / 'style.css'
        before = style.read_bytes()
        code, result = self.invoke(output=style)
        self.assertEqual(code, 1)
        self.assertIn('INPUT_ERROR', self.codes(result))
        self.assertEqual(style.read_bytes(), before)

    def test_report_written_outside_theme(self):
        report = self.base / 'report.json'
        code, result = self.invoke(output=report)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(report.read_text()), result)


if __name__ == '__main__':
    unittest.main()
