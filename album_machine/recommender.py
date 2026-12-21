"""Choosing albums."""

import random
from dataclasses import dataclass

from album_machine.catalogue import Album
from album_machine.moodmap import MOODS, distance, place_albums


@dataclass(frozen=True)
class Pick:
    album: Album
    why: str


@dataclass(frozen=True)
class Filters:
    """Narrows down which albums may be picked. The defaults allow everything."""

    genre: str | None = None
    decade: int | None = None
    skip: frozenset[int] = frozenset()

    def allow(self, album):
        return (
            (self.genre is None or self.genre in album.genres)
            and (self.decade is None or self.decade == album.decade)
            and album.number not in self.skip
        )


ANYTHING = Filters()


class Recommender:
    def __init__(self, catalogue):
        self.catalogue = catalogue
        self.places = place_albums(catalogue.albums)

    def near(self, point, count=6, filters=ANYTHING):
        """Albums closest to a point on the mood map."""
        albums = sorted(self._allowed(filters), key=lambda a: distance(self.places[a.number], point))
        return [Pick(a, join(a.moods[:3])) for a in one_per_artist(albums, count)]

    def match(self, moods, count=6, filters=ANYTHING):
        """Albums that best fit all of these moods. With no moods, the best rated ones."""
        def score(album):
            fit = sum(mood_fit(mood, album) for mood in moods) / len(moods) if moods else 0
            return fit + album.rating / 50  # The rating only settles near-ties

        albums = sorted(self._allowed(filters), key=score, reverse=True)
        return [Pick(a, self._why_match(a, moods)) for a in one_per_artist(albums, count)]

    def like(self, album, count=6, filters=ANYTHING):
        """Albums that feel like this one, by other artists."""
        def difference(other):
            shared_moods = set(album.moods) & set(other.moods)
            # By word, so that Alternative Rock is a bit like Punk Rock
            shared_genres = set(album.genre.replace("/", " ").split()) & set(
                other.genre.replace("/", " ").split()
            )
            return (
                distance(self.places[album.number], self.places[other.number])
                - 0.3 * len(shared_moods)
                - 0.3 * bool(shared_genres)
                - 0.2 * (album.genre == other.genre)
                + 0.004 * abs(album.year - other.year)
            )

        others = [a for a in self._allowed(filters) if a.artist != album.artist]
        others.sort(key=difference)
        return [Pick(a, self._why_like(album, a)) for a in one_per_artist(others, count)]

    def journey(self, start, end, steps=5, filters=ANYTHING):
        """Albums that lead from one feeling to another, in listening order."""
        picks, artists = [], set()
        for step in range(steps):
            along = step / (steps - 1) if steps > 1 else 1
            point = tuple(a + (b - a) * along for a, b in zip(start, end))
            left = [a for a in self._allowed(filters) if a.artist not in artists]
            if not left:
                break
            album = min(left, key=lambda a: distance(self.places[a.number], point))
            artists.add(album.artist)
            # Explain it with whichever of its moods suit this stage of the journey
            moods = sorted(album.moods, key=lambda mood: distance(MOODS[mood], point))
            picks.append(Pick(album, join(moods[:2])))
        return picks

    def surprise(self, filters=ANYTHING, rng=random):
        """Any album at all, or None if the filters leave nothing."""
        albums = self._allowed(filters)
        if not albums:
            return None
        album = rng.choice(albums)
        return Pick(album, join(album.moods[:3]))

    def _allowed(self, filters):
        return [album for album in self.catalogue.albums if filters.allow(album)]

    def _why_match(self, album, moods):
        exact = [mood for mood in moods if mood in album.moods]
        if exact or not moods:
            return join(exact or album.moods[:3])
        return "Close: " + join(album.moods[:2]).lower()

    def _why_like(self, album, other):
        shared = [mood for mood in album.moods if mood in other.moods]
        if shared:
            return "Also " + join(shared).lower()
        return join(other.moods[:3])


def mood_fit(mood, album):
    """1 if the album has this mood, less if it only has moods that are close to it."""
    if mood in album.moods:
        return 1
    gap = min(distance(MOODS[mood], MOODS[other]) for other in album.moods)
    return max(0, 0.7 * (1 - gap / 0.6))


def one_per_artist(albums, count):
    """The first albums in the list, without letting anyone (The Beatles) hog it."""
    chosen, artists = [], set()
    for album in albums:
        if album.artist not in artists:
            artists.add(album.artist)
            chosen.append(album)
    # Only repeat an artist when there is nobody else left
    chosen += [album for album in albums if album not in chosen]
    return chosen[:count]


def join(words):
    """['Sad', 'Warm', 'Calm'] -> 'Sad, warm and calm'"""
    words = [word if i == 0 else word.lower() for i, word in enumerate(words)]
    if len(words) < 2:
        return "".join(words)
    return f"{', '.join(words[:-1])} and {words[-1]}"
