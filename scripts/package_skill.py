"""Build an offline, deterministic Agensi ZIP and manifest; never upload."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "agensi" / "utility-bill-automation"
EXPECTED = {"SKILL.md", "references/review-rules.md", "references/example-session.md", "templates/report.md"}


def build(destination):
    files = sorted(
        (p for p in PACKAGE.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(PACKAGE).as_posix(),
    )
    names = {p.relative_to(PACKAGE).as_posix() for p in files}
    if names != EXPECTED or any(p.is_symlink() for p in PACKAGE.rglob("*")):
        raise ValueError("Unexpected or symlinked package files")
    entry = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
    if not entry.startswith("---\nname: utility-bill-automation\ndescription:"):
        raise ValueError("Invalid skill frontmatter")
    listing = json.loads((ROOT / "marketplace/listing.json").read_text(encoding="utf-8"))
    if listing["price"] != 19 or listing["pricing_type"] != "paid":
        raise ValueError("Expected proposed price of USD 19")
    payload = [{"path": p.relative_to(PACKAGE).as_posix(), "content": p.read_text(encoding="utf-8")} for p in files]
    if len(payload) > 100 or sum(len(f["content"].encode()) for f in payload) > 5_000_000:
        raise ValueError("Agent upload limits exceeded")
    destination.mkdir(parents=True, exist_ok=True)
    version = listing["version"]
    if not all(part.isascii() and part.isdecimal() for part in version.split(".")) or len(version.split(".")) != 3:
        raise ValueError("Expected a three-part numeric listing version")
    if f'  version: "{version}"' not in entry.split("---", 2)[1].splitlines():
        raise ValueError("Skill frontmatter and listing versions must match")
    archive = destination / f"utility-bill-automation-pro-{version}.zip"
    # The text payload is small. Storing it directly avoids compressor and OS
    # metadata differences between developer builds and release CI.
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_STORED) as bundle:
        for item in payload:
            info = zipfile.ZipInfo(item["path"], date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, item["content"].encode("utf-8"))
    manifest = {"archive": archive.name, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "proposed_price_usd": 19, "submitted": False,
                "files": [{"path": f["path"], "sha256": hashlib.sha256(f["content"].encode()).hexdigest()} for f in payload]}
    for name, data in (("manifest.json", manifest), ("submission-preview.json", dict(listing, files=payload))):
        with (destination / name).open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    print(json.dumps(build(parser.parse_args().output), indent=2))
