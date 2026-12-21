import random
import unittest

from album_machine.catalogue import Catalogue
from album_machine.moodmap import MOODS
from album_machine.recommender import Filters, Recommender, join


def numbers(picks):
    return [pick.album.number for pick in picks]


class RecommenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = Catalogue.load()
        cls.machine = Recommender(cls.catalogue)

    def test_dropping_the_needle_on_an_album_picks_it_first(self):
        for album in self.catalogue.albums:
            picks = self.machine.near(self.machine.places[album.number])
            self.assertEqual(picks[0].album, album)

    def test_exact_mood_matches_come_first(self):
        for pick in self.machine.match(["Heartbroken"], count=3):
            self.assertIn("Heartbroken", pick.album.moods)

    def test_rare_moods_fall_back_to_close_ones(self):
        # Only one album is "Meditative", v2 would have stopped there
        picks = self.machine.match(["Meditative"])
        self.assertEqual(len(picks), 6)
        self.assertEqual(picks[0].album.title, "A Love Supreme")
        self.assertTrue(picks[1].why.startswith("Close: "))

    def test_one_album_per_artist(self):
        artists = [pick.album.artist for pick in self.machine.match([], count=20)]
        self.assertEqual(len(artists), len(set(artists)))

    def test_artists_repeat_only_when_there_is_nobody_else(self):
        picks = self.machine.match([], filters=Filters(genre="Jazz"))
        self.assertEqual(
            sorted(p.album.artist for p in picks), ["John Coltrane", "Miles Davis", "Miles Davis"]
        )

    def test_filters(self):
        picks = self.machine.match([], count=100, filters=Filters("Rock", 1970, frozenset({7})))
        self.assertTrue(picks)
        self.assertNotIn(7, numbers(picks))
        for pick in picks:
            self.assertIn("Rock", pick.album.genres)
            self.assertEqual(pick.album.decade, 1970)

    def test_impossible_filters_give_nothing(self):
        nothing = Filters("Jazz", 2020)
        self.assertEqual(self.machine.near((0, 0), filters=nothing), [])
        self.assertEqual(self.machine.journey((0, 0), (1, 1), filters=nothing), [])
        self.assertIsNone(self.machine.surprise(nothing))

    def test_like_never_suggests_the_same_artist(self):
        abbey_road = self.catalogue.get(5)
        for pick in self.machine.like(abbey_road):
            self.assertNotEqual(pick.album.artist, "The Beatles")

    def test_like_weighs_genre_as_well_as_mood(self):
        kid_a = self.catalogue.get(20)
        for pick in self.machine.like(kid_a, count=3):
            self.assertTrue("Rock" in pick.album.genre or set(pick.album.moods) & set(kid_a.moods))

    def test_journeys_only_describe_albums_with_their_own_moods(self):
        for pick in self.machine.journey(MOODS["Sad"], MOODS["Joyful"], steps=6):
            for word in pick.why.lower().split(" and "):
                self.assertIn(word, [mood.lower() for mood in pick.album.moods])

    def test_a_journey_moves_from_start_to_end(self):
        picks = self.machine.journey(MOODS["Sad"], MOODS["Joyful"], steps=6)
        self.assertEqual(len(set(numbers(picks))), 6)
        across = [self.machine.places[n][0] for n in numbers(picks)]
        self.assertEqual(across, sorted(across))

    def test_a_one_step_journey_goes_straight_to_the_end(self):
        end = self.machine.places[97]
        self.assertEqual(numbers(self.machine.journey((1, -1), end, steps=1)), [97])

    def test_surprise_is_from_the_catalogue(self):
        self.assertIn(self.machine.surprise(rng=random.Random(1)).album, self.catalogue.albums)

    def test_join(self):
        self.assertEqual(join([]), "")
        self.assertEqual(join(["Sad"]), "Sad")
        self.assertEqual(join(["Sad", "Warm", "Calm"]), "Sad, warm and calm")


if __name__ == "__main__":
    unittest.main()
