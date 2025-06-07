import tkinter as tk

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
        #Display next frame and hide intro frame
        pass

    def on_genre_clicked(self):
        pass




if __name__ == "__main__":
    root = tk.Tk()
    app = AlbumRecommenderUI(root)
    root.mainloop()
