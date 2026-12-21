"""Loading the albums and looking things up in them."""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

ALBUMS_FILE = Path(__file__).parent / "data" / "albums.json"


@dataclass(frozen=True)
class Album:
    number: int
    title: str
    artist: str
    year: int
    genre: str
    rating: float
    moods: tuple[str, ...]

    @property
    def genres(self):
        """'Pop/Rock' counts as both Pop and Rock."""
        return tuple(self.genre.split("/"))

    @property
    def decade(self):
        return self.year // 10 * 10

    def __str__(self):
        return f"{self.title} — {self.artist} ({self.year})"


class Catalogue:
    def __init__(self, albums):
        self.albums = tuple(albums)
        self._by_number = {album.number: album for album in self.albums}
        if len(self._by_number) != len(self.albums):
            raise ValueError("Two albums share the same number")

    @classmethod
    def load(cls, path=ALBUMS_FILE):
        rows = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(
            Album(
                number=row["#"],
                title=row["Title"],
                artist=row["Artist"],
                year=row["Year"],
                genre=row["Genre"],
                rating=row["Rating"],
                moods=tuple(row["Moods"]),
            )
            for row in rows
        )

    def get(self, number):
        """The album with this number, or None."""
        return self._by_number.get(number)

    def search(self, text):
        """Albums whose title or artist contains the text, best rated first."""
        text = plain(text)
        found = [a for a in self.albums if text in plain(f"{a.title} {a.artist}")]
        return sorted(found, key=lambda a: -a.rating)

    @property
    def moods(self):
        return sorted({mood for album in self.albums for mood in album.moods})

    @property
    def genres(self):
        """Genres, most common first."""
        counts = Counter(genre for album in self.albums for genre in album.genres)
        return sorted(counts, key=lambda genre: (-counts[genre], genre))

    @property
    def decades(self):
        return sorted({album.decade for album in self.albums})


def plain(text):
    """Lower-case, with the catalogue's typographic quotes and hyphens made typeable."""
    for fancy, simple in {"’": "'", "‘": "'", "‐": "-", "“": '"', "”": '"', "é": "e", "É": "E"}.items():
        text = text.replace(fancy, simple)
    return text.casefold().strip()
