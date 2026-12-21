import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont
from pathlib import Path

from new_version.album_recommender import AlbumRecommender


class AlbumRecommenderUI():
    def __init__(self, root):

        self.recommender = AlbumRecommender()
        self.result_labels = []

        self.default_font = tkFont.Font(family='Courier', size=12, weight='bold')


        self.root = root
        self.root.title("Album Recommender")

        self.root.geometry("450x400")

        self.create_intro_frame()


        self.root.resizable(False, False)


    def create_intro_frame(self):
        self.intro_frame = ttk.Frame(self.root)
        self.intro_frame.pack(fill="both", expand=True)

        # Center container
        center_frame = ttk.Frame(self.intro_frame)
        center_frame.place(relx=0.5, rely=0.5, anchor="center")

        self.create_title(center_frame).pack(pady=(0, 20))  # Space between title and button

        start_button = ttk.Button(center_frame, text="START", command=self.start_button_clicked)
        start_button.pack(side="bottom")

    def create_title(self, parent):
        # images/image.png was never committed, so fall back to plain text without it (or without Pillow)
        image_path = Path(__file__).parent.parent / "images" / "image.png"
        try:
            from PIL import Image, ImageTk
            image = Image.open(image_path).resize((300, 300), Image.Resampling.LANCZOS)
        except (ImportError, OSError):
            return ttk.Label(parent, text="Album\nRecommendation\nMachine", justify="center",
                             font=("Courier", 28, "bold"))
        self.ascii_image = ImageTk.PhotoImage(image)
        return ttk.Label(parent, image=self.ascii_image)

    def start_button_clicked(self):
        # Hides start screen
        self.intro_frame.destroy()

        # Shows home screen
        self.create_home_frame()


    def create_home_frame(self):
        self.home_frame = tk.Frame(self.root)
        self.home_frame.pack(fill=tk.BOTH, expand=True)

        self.label2 = tk.Label(self.home_frame, text="Would you like a recommendation based on genre or mood?", font=self.default_font)
        self.label2.grid(row=0, column=0, columnspan=2, pady=(20, 10), padx = 20)

        self.button1 = tk.Button(self.home_frame, text="Mood", command=self.on_mood_clicked)
        self.button1.grid(row=1, column=0, padx=10, pady=10)

        self.button2 = tk.Button(self.home_frame, text="Genre", command=self.on_genre_clicked)
        self.button2.grid(row=1, column=1, padx=10, pady=10)

    def on_mood_clicked(self):
        self.home_frame.pack_forget()
        mood_frame = tk.Frame(self.root)
        mood_frame.pack(fill=tk.BOTH, expand=True)

        back_button = tk.Button(mood_frame, text="Back", command=lambda: self.back_to_intro(mood_frame))
        back_button.pack()

        label_mood = tk.Label(mood_frame, text = "What kind of mood are you after?", font=self.default_font)
        label_mood.pack()

        moods = self.recommender.get_total_moods()

        Combo = ttk.Combobox(mood_frame, values=sorted(moods))
        Combo.set("Pick an Option")
        Combo.pack(padx=5, pady=5)

        recommend_button = tk.Button(mood_frame, text="Recommend!", command=lambda: self.recommend_album_by_mood(Combo.get(), mood_frame))
        recommend_button.pack()

    def on_genre_clicked(self):
        self.home_frame.pack_forget()
        genre_frame = tk.Frame(self.root)
        genre_frame.pack(fill=tk.BOTH, expand=True)

        back_button = tk.Button(genre_frame, text="Back", command=lambda: self.back_to_intro(genre_frame))
        back_button.pack()

        label_mood = tk.Label(genre_frame, text="What kind of genre are you after?", font=self.default_font)
        label_mood.pack()

        genres = self.recommender.get_total_genres()

        self.genre_combo = ttk.Combobox(genre_frame, values=sorted(genres))
        self.genre_combo.set("Pick an Option")
        self.genre_combo.pack(padx=5, pady=5)

        recommend_button = tk.Button(genre_frame, text="Recommend!", command=lambda: self.recommend_album_by_genre(self.genre_combo.get(), genre_frame))
        recommend_button.pack()

    def back_to_intro(self, current_frame):
        current_frame.destroy()
        self.create_home_frame()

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
