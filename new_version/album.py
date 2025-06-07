from typing import override


class Album:
    def __init__(self, title, artist, year, genre, moods=None):
        self.__title = title
        self.__artist = artist
        self.__year = year
        self.__genre = genre
        self.__moods = moods if moods is not None else []

    @override
    def __str__(self):
        display = f"{self.__title} — {self.__artist} ({self.__year})"
        return display

    def get_title(self):
        return self.__title

    def get_artist(self):
        return self.__artist

    def get_year(self):
        return self.__year

    def get_genre(self):
        return self.__genre

    def get_moods(self):
        return self.__moods



