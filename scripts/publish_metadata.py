"""Build the signed release metadata an installed Storytold build can adopt (ADR-003).

Reads the reviewed config/releases.json and config/signatures.json at this
checkout, checks that every pin passes this build's launch gates and that
docs/source-ledger.md records each pinned tag with its commit
(`<App> v<version> (`<commit>`` as the reviews write it), and writes
`storytold-release-metadata.json`. With --sign, the release workflow's keyless
cosign identity signs it into `<document>.sigstore.json`; a local run without
OIDC cannot sign, and an unsigned document is refused by every client.

The ledger check is mechanical: it proves the review record names the pin, not
that the review was thorough. Publishing the signed pair (for example as the
assets of one fixed GitHub release) is an operator decision outside this script;
nothing here uploads anything.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from storytold_tools.build import disposable
from storytold_tools.catalog import launchable, load_catalog
from storytold_tools.common import ROOT, StorytoldError, encoded, require
from storytold_tools.release_metadata import DEFAULT_LIFETIME, MAX_LIFETIME, build, validate
from storytold_tools.releases import load_releases, load_signatures


def unreviewed(releases: dict, catalog: dict, ledger: str) -> list[str]:
    """Pins the source ledger does not name as `<App> v<version> (`<commit>``."""
    missing = []
    for app, row in releases['apps'].items():
        pattern = re.escape(catalog[app]['name']) + r'\s+' + re.escape(row['tag']) + r'\s*\(`' + row['commit'][:7]
        if not re.search(pattern, ledger):
            missing.append(f"{app} {row['tag']} ({row['commit'][:7]})")
    return missing


def document(root: Path = ROOT, *, serial: int | None, issued: datetime, lifetime: timedelta, revoked: list[str]) -> dict:
    releases = load_releases(root); signatures = load_signatures(root, releases); catalog = load_catalog(root)
    blocked = sorted(app for app, row in releases['apps'].items() if not launchable(app, row['version']))
    require(not blocked, f'pins outside the launch gates: {", ".join(blocked)}')
    missing = unreviewed(releases, catalog, (root / 'docs/source-ledger.md').read_text(encoding='utf-8'))
    require(not missing, 'the source ledger does not record these pins, so no metadata may carry them: ' + ', '.join(missing))
    doc = build(releases, signatures, serial=serial or int(issued.timestamp()), issued=issued, lifetime=lifetime, revoked=revoked)
    return validate(doc, releases)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description='Write the release metadata document for this checkout (and sign it in CI with --sign).')
    p.add_argument('--output', required=True, help='Path of the document; the bundle is written beside it as <name>.sigstore.json')
    p.add_argument('--serial', type=int, help='Strictly increasing serial (default: the issue time in Unix seconds)')
    p.add_argument('--lifetime-days', type=int, default=DEFAULT_LIFETIME.days, help=f'Days until clients refuse it (1-{MAX_LIFETIME.days})')
    p.add_argument('--revoke', action='append', default=[], metavar='SHA256', help='Archive or binary SHA-256 no client may install (repeatable)')
    p.add_argument('--sign', action='store_true', help='Sign keyless with cosign (the release workflow identity; needs GitHub Actions OIDC)')
    args = p.parse_args(argv)
    try:
        require(1 <= args.lifetime_days <= MAX_LIFETIME.days, f'--lifetime-days must be 1 to {MAX_LIFETIME.days}')
        out = Path(args.output).resolve()
        doc = document(serial=args.serial, issued=datetime.now(timezone.utc).replace(microsecond=0),
                       lifetime=timedelta(days=args.lifetime_days), revoked=args.revoke)
        if out.parent == ROOT / 'dist':
            disposable(ROOT, 'dist')  # owned like the other build outputs, so `make clean` and `make dist` keep working
        else:
            require(out.parent.is_dir(), f'{out.parent} does not exist')
        out.write_bytes(encoded(doc))
        if args.sign:
            from scripts.sign_releases import cosign_sign_blob
            cosign = shutil.which('cosign')
            require(cosign, 'cosign is required for --sign')
            cosign_sign_blob(cosign)(out)
        sys.stdout.write(encoded({'document': str(out), 'serial': doc['serial'], 'issued': doc['issued'], 'expires': doc['expires'],
                                  'signed': bool(args.sign), 'revoked': doc['revoked']}).decode())
        return 0
    except (OSError, ValueError, StorytoldError) as exc:
        print('storytold publish-metadata: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
