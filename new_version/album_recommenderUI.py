import tkinter as tk
from tkinter import ttk

from new_version import album_recommender
from new_version.album_recommender import AlbumRecommender


class AlbumRecommenderUI():
    def __init__(self, root):
        self.recommender = AlbumRecommender()

        self.root = root
        self.root.title("Album Recommender")

        self.root.resizable(False, False)

        self.root.geometry("400x400")
        self.intro_frame = tk.Frame(self.root)
        self.intro_frame.pack(fill=tk.BOTH, expand=True)

        self.label = tk.Label(self.intro_frame, text = "Welcome to Album Recommender!")
        self.label.pack()

        self.label2 = tk.Label(self.intro_frame, text = "Would you like a recommendation based on genre or mood?")
        self.label2.pack()

        self.button1 = tk.Button(self.intro_frame, text = "Mood", command=self.on_mood_clicked)
        self.button1.pack()

        self.button2 = tk.Button(self.intro_frame, text="Genre", command=self.on_genre_clicked)
        self.button2.pack()

    def on_mood_clicked(self):
        self.intro_frame.forget()
        mood_frame = tk.Frame(self.root)
        mood_frame.pack(fill=tk.BOTH, expand=True)

        label_mood = tk.Label(mood_frame, text = "What kind of mood are you after?")
        label_mood.pack()

        moods = self.recommender.get_total_moods()

        Combo = ttk.Combobox(mood_frame, values=sorted(moods))
        Combo.set("Pick an Option")
        Combo.pack(padx=5, pady=5)


    def on_genre_clicked(self):
        self.intro_frame.forget()
        genre_frame = tk.Frame(self.root)
        genre_frame.pack(fill=tk.BOTH, expand=True)

        label_mood = tk.Label(genre_frame, text="What kind of genre are you after?")
        label_mood.pack()

        genres = self.recommender.get_total_genres()

        Combo = ttk.Combobox(genre_frame, values=sorted(genres))
        Combo.set("Pick an Option")
        Combo.pack(padx=5, pady=5)





if __name__ == "__main__":
    root = tk.Tk()
    app = AlbumRecommenderUI(root)
    root.mainloop()
