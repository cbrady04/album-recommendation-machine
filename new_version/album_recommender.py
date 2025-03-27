import album_data
import album

class AlbumRecommender:
    albums = []
    for album_info in album_data.album_data:
        albums.append(album.Album(
            title=album_info["title"],
            artist=album_info["artist"],
            year=album_info["year"],
            genre=album_info["genre"],
            moods=album_info.get("moods")
        ))

    def get_albums(self):
        return self.albums

    def mood_recommendation(self, prompt):
        pass
        #return matching_albums

    def genre_recommendation(self, prompt):
        pass
        #return matching_albums

