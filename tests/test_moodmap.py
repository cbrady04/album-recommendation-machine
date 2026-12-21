import itertools
import unittest

from album_machine import moodmap
from album_machine.catalogue import Catalogue


class MoodMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = Catalogue.load()
        cls.places = moodmap.place_albums(cls.catalogue.albums)

    def test_every_mood_in_the_catalogue_is_on_the_map(self):
        self.assertEqual(set(self.catalogue.moods) - set(moodmap.MOODS), set())

    def test_everything_is_inside_the_map(self):
        for x, y in [*moodmap.MOODS.values(), *self.places.values()]:
            self.assertTrue(-1 <= x <= 1 and -1 <= y <= 1, (x, y))

    def test_albums_do_not_overlap(self):
        for a, b in itertools.combinations(self.places.values(), 2):
            self.assertGreater(moodmap.distance(a, b), moodmap.MIN_GAP * 0.9)

    def test_albums_land_where_you_would_expect(self):
        blue, kind_of_blue = self.places[3], self.places[31]
        master_of_puppets, thriller = self.places[97], self.places[12]
        self.assertLess(blue[0], 0)
        self.assertLess(kind_of_blue[1], 0)
        self.assertGreater(master_of_puppets[1], 0)
        self.assertGreater(thriller[0], master_of_puppets[0])

    def test_places_are_the_same_every_time(self):
        self.assertEqual(self.places, moodmap.place_albums(self.catalogue.albums))


if __name__ == "__main__":
    unittest.main()
