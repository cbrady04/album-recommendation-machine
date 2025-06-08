import tkinter as tk
from tkinter import ttk

from new_version import album_recommender
from new_version.album_recommender import AlbumRecommender


class AlbumRecommenderUI():
    def __init__(self, root):
        self.recommender = AlbumRecommender()
        self.result_labels = []


        self.root = root
        self.root.title("Album Recommender")

        self.create_intro_frame()

        self.root.resizable(False, False)

        self.root.geometry("400x400")
    def create_intro_frame(self):
        self.intro_frame = tk.Frame(self.root)
        self.intro_frame.pack(fill=tk.BOTH, expand=True)

        self.label = tk.Label(self.intro_frame, text="Welcome to Album Recommender!")
        self.label.pack()

        self.label2 = tk.Label(self.intro_frame, text="Would you like a recommendation based on genre or mood?")
        self.label2.pack()

        self.button1 = tk.Button(self.intro_frame, text="Mood", command=self.on_mood_clicked)
        self.button1.pack()

        self.button2 = tk.Button(self.intro_frame, text="Genre", command=self.on_genre_clicked)
        self.button2.pack()

    def on_mood_clicked(self):
        self.intro_frame.pack_forget()
        mood_frame = tk.Frame(self.root)
        mood_frame.pack(fill=tk.BOTH, expand=True)

        back_button = tk.Button(mood_frame, text="Back", command=lambda: self.back_to_intro(mood_frame))
        back_button.pack()

        label_mood = tk.Label(mood_frame, text = "What kind of mood are you after?")
        label_mood.pack()

        moods = self.recommender.get_total_moods()

        Combo = ttk.Combobox(mood_frame, values=sorted(moods))
        Combo.set("Pick an Option")
        Combo.pack(padx=5, pady=5)

        recommend_button = tk.Button(mood_frame, text="Recommend!", command=lambda: self.recommend_album_by_mood(Combo.get(), mood_frame))
        recommend_button.pack()

    def on_genre_clicked(self):
        self.intro_frame.pack_forget()
        genre_frame = tk.Frame(self.root)
        genre_frame.pack(fill=tk.BOTH, expand=True)

        back_button = tk.Button(genre_frame, text="Back", command=lambda: self.back_to_intro(genre_frame))
        back_button.pack()

        label_mood = tk.Label(genre_frame, text="What kind of genre are you after?")
        label_mood.pack()

        genres = self.recommender.get_total_genres()

        self.genre_combo = ttk.Combobox(genre_frame, values=sorted(genres))
        self.genre_combo.set("Pick an Option")
        self.genre_combo.pack(padx=5, pady=5)

        recommend_button = tk.Button(genre_frame, text="Recommend!", command=lambda: self.recommend_album_by_genre(self.genre_combo.get(), genre_frame))
        recommend_button.pack()

    def back_to_intro(self, current_frame):
        current_frame.destroy()
        self.create_intro_frame()

    def recommend_album_by_mood(self, mood, parent_frame):
        for label in self.result_labels:
            label.destroy()
        self.result_labels.clear()

        albums = self.recommender.recommend_mood(mood)
        for album in albums:
            label = tk.Label(parent_frame, text=album)
            label.pack()
            self.result_labels.append(label)

    def recommend_album_by_genre(self, genre, parent_frame):
        for label in self.result_labels:
            label.destroy()
        self.result_labels.clear()

        albums = self.recommender.recommend_genre(genre)
        for album in albums:
            label = tk.Label(parent_frame, text=album)
            label.pack()
            self.result_labels.append(label)



if __name__ == "__main__":
    root = tk.Tk()
    app = AlbumRecommenderUI(root)
    root.mainloop()
