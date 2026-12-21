from album_machine.catalogue import Catalogue


def first_hundred():
    """The original albums, so that adding new ones doesn't break tests about specific picks."""
    return Catalogue(album for album in Catalogue.load().albums if album.number <= 100)
