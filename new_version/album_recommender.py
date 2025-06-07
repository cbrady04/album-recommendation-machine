from new_version import album_data
import album

class AlbumRecommender:
    albums = []
    for album_info in album_data.album_data:
        albums.append(album.Album(
            title=album_info["Title"],
            artist=album_info["Artist"],
            year=album_info["Year"],
            genre=album_info["Genre"],
            moods=album_info["Moods"]
        ))

    def get_albums(self):
        return self.albums

    def get_total_moods(self):
        return list(set(mood for album_i in self.get_albums() for mood in album_i.get_moods()))

    def get_total_genres(self):
        return list(set(album_i.get_genre() for album_i in self.get_albums()))

    def select_mood(self, prompt):
        total_moods = self.get_total_moods()
        matching_moods = [mood for mood in total_moods if mood.lower().startswith(prompt.lower())]
        return matching_moods

    def select_genre(self, prompt):
        total_genres = list(set(album_i.get_genre() for album_i in self.get_albums()))
        matching_genres = [genre for genre in total_genres if genre.lower().startswith(prompt.lower())]
        return matching_genres

    def recommend_mood(self, mood):
        matching_albums = [album for album in self.get_albums() if mood in album.get_moods()]
        return matching_albums

    def recommend_genre(self, genre):
        matching_albums = [album for album in self.get_albums() if genre == album.get_genre()]
        return matching_albums


