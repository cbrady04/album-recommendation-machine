import json
from pathlib import Path

# The albums live in one JSON file that every version of the machine shares.
ALBUMS_FILE = Path(__file__).parent.parent / "album_machine" / "data" / "albums.json"

album_data = json.loads(ALBUMS_FILE.read_text(encoding="utf-8"))
