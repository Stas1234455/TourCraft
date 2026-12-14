"""Rebuild the bundled selection in a temporary folder without touching live JSON."""
from pathlib import Path
from tempfile import TemporaryDirectory
from prepare_data import prepare

root = Path(__file__).resolve().parent.parent
with TemporaryDirectory() as folder:
    out = Path(folder)
    prepare(root / 'source/selected-fields.csv', out)
    for name in ('destinations.json', 'regions.json', 'import-report.json'):
        assert (out / name).read_bytes() == (root / 'data' / name).read_bytes(), name
print('PASS: all three generated JSON files match the bundled selection byte for byte.')
