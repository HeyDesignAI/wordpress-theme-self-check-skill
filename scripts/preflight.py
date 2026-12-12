#!/usr/bin/env python3
"""Read-only structural checks. Does not execute theme code or prove review readiness."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
from urllib.parse import unquote
import zipfile

REQUIRED = ('Theme Name', 'Author', 'Description', 'Version', 'Requires at least',
            'Tested up to', 'Requires PHP', 'License', 'License URI', 'Text Domain')
IGNORED = {'.git', '.DS_Store', '__MACOSX'}


def headers(text):
    return {key.lower(): value.strip() for key, value in re.findall(
        r'^\s*(?:/\*+|\*)?\s*([A-Za-z][A-Za-z ]+):\s*(.*?)\s*$', text, re.M)}


def image_size(data):
    if data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) >= 24:
        return struct.unpack('>II', data[16:24])
    if data[:2] == b'\xff\xd8':
        pos = 2
        while pos + 3 < len(data):
            if data[pos] != 255:
                raise ValueError('Invalid JPEG marker')
            while pos < len(data) and data[pos] == 255:
                pos += 1
            if pos >= len(data):
                break
            marker = data[pos]
            pos += 1
            if marker in (0xD9, 0xDA):
                break
            if marker == 0x01 or 0xD0 <= marker <= 0xD7:
                continue
            length = int.from_bytes(data[pos:pos + 2], 'big')
            if length < 2 or pos + length > len(data):
                raise ValueError('Invalid JPEG segment')
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                          0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                height, width = struct.unpack('>HH', data[pos + 3:pos + 7])
                return width, height
            pos += length
    raise ValueError('Cannot read PNG/JPEG dimensions')


def run(args):
    findings = []
    def add(level, code, message):
        findings.append(dict(level=level, code=code, message=message))

    root = args.theme.resolve()
    if not root.is_dir():
        raise ValueError('Theme argument must be an existing release directory')
    files = {}
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root)
        if any(part in IGNORED for part in rel.parts):
            continue
        if p.is_symlink():
            add('error', 'SOURCE_SYMLINK', str(rel))
        elif p.is_file():
            if p.stat().st_size > 64 * 1024 * 1024:
                add('error', 'LARGE_SOURCE_FILE', str(rel))
            else:
                files[rel.as_posix()] = p.read_bytes()

    for name in files:
        parts = PurePosixPath(name).parts
        if any(part.startswith('.') or part in ('node_modules', '__MACOSX') for part in parts) or Path(name).suffix.lower() in ('.zip', '.sql', '.sh'):
            add('error', 'UNEXPECTED_RELEASE_FILE', name)

    style = files.get('style.css', b'').decode('utf-8-sig', errors='replace')
    comment = re.search(r'/\*(.*?)\*/', style, re.S)
    meta = headers(comment.group(1) if comment else '')
    for key in REQUIRED:
        if not meta.get(key.lower()):
            add('error', 'MISSING_HEADER', key)
    slug = args.slug or meta.get('text domain', root.name)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        add('error', 'INVALID_SLUG', slug)
    if meta.get('text domain') != slug:
        add('error', 'TEXT_DOMAIN_MISMATCH', 'Text Domain differs from requested slug')
    if root.name != slug:
        add('review', 'SOURCE_DIRECTORY_NAME', 'Source directory differs from slug; final ZIP root must match')
    for key in ('requires at least', 'tested up to', 'requires php'):
        if meta.get(key) and not re.fullmatch(r'\d+(?:\.\d+)+', meta[key]):
            add('error', 'NON_NUMERIC_COMPATIBILITY', key)
    if meta.get('version') and not re.fullmatch(r'\d+(?:\.\d+){1,2}', meta['version']):
        add('review', 'VERSION_FORMAT', 'Confirm the current directory version-format requirement')
    if not meta.get('template') and not ('index.php' in files or 'templates/index.html' in files):
        add('error', 'MISSING_ENTRY_TEMPLATE', 'Standalone themes need index.php or templates/index.html')
    if 'templates/index.html' in files and 'theme.json' not in files and not meta.get('template'):
        add('error', 'MISSING_THEME_JSON', 'Block theme has no theme.json')
    if 'theme.json' in files:
        try:
            document = json.loads(files['theme.json'])
            if not isinstance(document, dict):
                raise ValueError('theme.json must contain an object')
        except (ValueError, UnicodeError) as e:
            add('error', 'INVALID_THEME_JSON', str(e))
    readme = files.get('readme.txt', b'').decode('utf-8-sig', errors='replace')
    if not readme:
        add('error', 'MISSING_README', 'readme.txt')
    else:
        rm = headers(readme.split('== Description ==')[0])
        if rm.get('stable tag') and rm['stable tag'] != meta.get('version'):
            add('error', 'VERSION_MISMATCH', 'readme Stable tag and style.css Version differ')
        for key in ('requires at least', 'tested up to', 'requires php', 'license'):
            if rm.get(key) and meta.get(key) and rm[key] != meta[key]:
                add('review', 'README_METADATA_DIFFERENCE', key + ': compare meaning, including equivalent license spellings')
        if not re.search(r'copyright|©', readme, re.I):
            add('review', 'COPYRIGHT_NOTICE', 'Check theme copyright and adjacent license declaration')
    lic = meta.get('license', '')
    if 'gpl' in lic.lower() and not re.fullmatch(r'(?:A?GPL|LGPL)-\d\.\d-(?:only|or-later)', lic):
        add('review', 'LICENSE_IDENTIFIER', 'Confirm an accurate SPDX identifier; do not change license rights')
    if not any(Path(n).name.lower().startswith(('license', 'licence', 'copying')) for n in files):
        add('review', 'LICENSE_TEXT', 'Check required full license texts for theme and bundled assets')
    if f'languages/{slug}.pot' not in files:
        add('review', 'POT_NOT_FOUND', 'Workflow release gate: generate and inspect translation coverage')
    elif not re.search(rb'^msgid ".+', files[f'languages/{slug}.pot'], re.M):
        add('review', 'POT_EMPTY', 'Translation file has no nonempty msgid; inspect extraction coverage')
    if not meta.get('theme uri'):
        add('info', 'OPTIONAL_THEME_URI', 'Omitted; do not invent a URL to remove a recommendation')

    screenshots = [n for n in ('screenshot.png', 'screenshot.jpg', 'screenshot.jpeg') if n in files]
    if not screenshots:
        add('review', 'SCREENSHOT_MISSING', 'Inspect the directory preview requirement')
    for name in screenshots:
        try:
            width, height = image_size(files[name])
            if min(width, height) <= 0 or width > 1200 or height > 900 or width * 3 != height * 4:
                add('error', 'SCREENSHOT_DIMENSIONS', f'{name}: {width}x{height}; expected 4:3, at most 1200x900')
            if len(files[name]) > 500 * 1024:
                add('review', 'SCREENSHOT_SIZE', f'{name}: {len(files[name])} bytes; consider compression, not an automatic rejection')
        except (ValueError, struct.error) as e:
            add('error', 'SCREENSHOT_FORMAT', f'{name}: {e}')

    for name, data in files.items():
        if name.endswith('.css'):
            text = re.sub(r'/\*.*?\*/', '', data.decode('utf-8', errors='replace'), flags=re.S)
            for raw in re.findall(r'url\(\s*([^)]*)\s*\)', text, re.I):
                url = raw.strip().strip('\"\'')
                if url.startswith(('http:', 'https:', '//')):
                    add('review', 'REMOTE_CSS_RESOURCE', name + ': remote CSS resource; inspect consent and loading behavior')
                elif url and not url.startswith(('data:', '#', '/')) and not any(c in url for c in ('(', ')', '\\')):
                    target = (root / Path(name).parent / unquote(url.split('?')[0].split('#')[0])).resolve()
                    if not target.is_relative_to(root) or not target.is_file():
                        add('error', 'MISSING_CSS_ASSET', f'{name}: {url}')

    archive_info = None
    if args.zip:
        archive = args.zip.resolve()
        archive_info = dict(path=str(archive), bytes=archive.stat().st_size,
                            sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        if archive.stat().st_size > args.max_zip_mib * 1024 * 1024:
            add('error', 'ZIP_SIZE_LIMIT', 'Exceeds configured limit; verify current upload form')
        with zipfile.ZipFile(archive) as z:
            infos = z.infolist()
            seen = set()
            packaged = {}
            # Bound expansion before reading members. Never extract an untrusted archive.
            if sum(i.file_size for i in infos) > 256 * 1024 * 1024:
                raise ValueError('ZIP expanded size exceeds this helper safety limit (256 MiB)')
            for item in infos:
                path = PurePosixPath(item.filename)
                if item.filename in seen:
                    add('error', 'DUPLICATE_ZIP_ENTRY', item.filename)
                seen.add(item.filename)
                if path.is_absolute() or '..' in path.parts or '\\' in item.filename or not path.parts or path.parts[0] != slug:
                    add('error', 'INVALID_ZIP_ROOT_OR_PATH', item.filename)
                    continue
                if stat.S_ISLNK(item.external_attr >> 16):
                    add('error', 'ZIP_SYMLINK', item.filename)
                    continue
                if not item.is_dir():
                    relative = PurePosixPath(*path.parts[1:]).as_posix()
                    packaged[relative] = z.read(item)
            archive_info['files'] = len(packaged)
            for name in sorted(files.keys() | packaged.keys()):
                if files.get(name) != packaged.get(name):
                    add('error', 'ZIP_SOURCE_PARITY', name + ': missing, extra or different bytes')

    return dict(static_status='fail' if any(f['level'] == 'error' for f in findings) else 'pass',
                review_status='not_assessed', theme=str(root), slug=slug,
                version=meta.get('version'), source_files=len(files), archive=archive_info,
                findings=findings,
                limits=['No PHP execution, Theme Check, runtime Customizer counting, translation coverage, licensing verification or browser QA performed.'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('theme', type=Path, help='Prepared theme release directory')
    parser.add_argument('--zip', type=Path, help='Optional ZIP to check byte-for-byte against release directory')
    parser.add_argument('--slug', help='Expected directory slug; defaults to Text Domain')
    parser.add_argument('--max-zip-mib', type=float, default=10, help='Configured upload limit; verify current form (default: 10)')
    parser.add_argument('--output', type=Path, help='Optional JSON report path')
    args = parser.parse_args()
    try:
        if args.max_zip_mib <= 0:
            raise ValueError('--max-zip-mib must be positive')
        if args.output:
            output_path = args.output.resolve()
            if output_path.is_relative_to(args.theme.resolve()) or (args.zip and output_path == args.zip.resolve()):
                raise ValueError('Report output must be outside the theme and must not overwrite the ZIP')
        result = run(args)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as e:
        result = dict(static_status='fail', review_status='not_assessed',
                      findings=[dict(level='error', code='INPUT_ERROR', message=str(e))])
    output = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output and not (args.output.resolve().is_relative_to(args.theme.resolve()) or (args.zip and args.output.resolve() == args.zip.resolve())):
        args.output.write_text(output, encoding='utf-8')
    print(output, end='')
    return 1 if result['static_status'] == 'fail' else 0


if __name__ == '__main__':
    sys.exit(main())
