"""Import an Albato Site Editor ZIP without executing its contents."""
import sys
import re
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1] / "theme" / "albato"
files = {}
with ZipFile(sys.argv[1]) as archive:
    for entry in archive.infolist():
        if entry.is_dir():
            continue
        path = Path(entry.filename)
        if (path.is_absolute() or path.drive or path.root or
                any(p.startswith(".") or ":" in p for p in path.parts) or
                not (root / path).resolve().is_relative_to(root.resolve()) or
                path.suffix.lower() not in ".html .css .php .js .svg .png .jpg .woff2 .txt .json .md".split()):
            raise ValueError(path)
        data = archive.read(entry)
        if re.search(rb"""(?i)sk-[\w-]{25,}|gh[pousr]_[\w]{30,}|BEGIN [A-Z ]*PRIVATE KEY|\d{8,}:[\w-]{30,}|(?:password|secret|token|api[_-]?key)['"]?\s*(?:=>|=|:)\s*['"][^'"]{8,}['"]""", data):
            raise ValueError(f"Review possible credential in {path}")
        files[path] = data
if b"Fortschritte messen" not in files[Path("templates/page-ki-sichtbarkeit.html")]:
    raise ValueError("Missing updated KI template")
for path, data in files.items():
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists() or target.read_bytes() != data:
        target.write_bytes(data)
print(f"DONE theme/albato {len(files)} files {sum(map(len, files.values()))} bytes")
