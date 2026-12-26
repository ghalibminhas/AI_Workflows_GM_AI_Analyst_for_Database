"""Print the fingerprint of each saved result, to compare with review_checks.sql."""
import hashlib
from pathlib import Path

for f in sorted((Path(__file__).parent / "data").glob("query_*.csv")):
    lines = sorted(f.read_text(encoding="utf-8").splitlines()[1:])
    print(f.stem, len(lines), hashlib.md5("|".join(lines).encode()).hexdigest())
