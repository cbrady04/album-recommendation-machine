import album_data
import time

def main():
    #Display welcome screen
    display_welcome()
    time.sleep(1)


    #What mood are you in? Start typing... (search bar - drop-down box)
    user_name = input("What is your name? ")
    print("Welcome to my album recommendation machine, " + user_name.title() + "!")
    time.sleep(1)
    type = None

    while type == None:
        rec_input = input("Would you like me to recommend based on mood or genre? ")
        if rec_input[0].lower() == "m":
            type = "mood"
        elif rec_input[0].lower() == "g":
            type = "genre"
        else:
            print("Please enter either mood or genre. ")

    time.sleep(1)


    if type == "mood":
        target_mood = matching_mood()
        for album in album_data.album_data:
            if target_mood in album["Moods"]:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])

    elif type == "genre":
        target_genre= matching_genre()
        for album in album_data.album_data:
            if album["Genre"] == target_genre:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])


def matching_mood():
    available_moods = []
    for album in album_data.album_data:
        for mood in album['Moods']:
            if mood not in available_moods:
                available_moods.append(mood)

    print("Great! What kind of mood are you after? ")

    while True:
        starting = input("Enter the first few letters and I'll show you what's available... ")
        matching_moods = [mood for mood in available_moods if mood.lower().startswith(starting.lower())]

        if starting.lower() in [mood.lower() for mood in available_moods]:
            # Exact match found — return immediately
            return next(mood for mood in available_moods if mood.lower() == starting.lower())

        print("Options: " + ", ".join(matching_moods) if matching_moods else "No matches found.")


def matching_genre():
    available_genres = []
    for album in album_data.album_data:
        if album['Genre'] not in available_genres:
            available_genres.append(album['Genre'])

    print("Great! What kind of genre are you after? ")

    while True:
        starting = input("Enter the first few letters and I'll show you what's available... ")
        matching_genres = [genre for genre in available_genres if genre.lower().startswith(starting.lower())]

        if starting.lower() in [genre.lower() for genre in available_genres]:
            # Exact match found — return immediately
            return next(genre for genre in available_genres if genre.lower() == starting.lower())

        print("Options: " + ", ".join(matching_genres) if matching_genres else "No matches found.")


def display_album(title, genre, year, artist):
    print("-------------------------")
    print("Title: " + title)
    print("Artist: " + artist)
    print("Year: " + str(year))
    print("Genre: " + genre)
    print("-------------------------")

def display_welcome():
    print("            _ _ ")
    print("     /\\   | | | ")
    print("    /  \\  | | |__  _   _ _ __ ___ ")
    print("   / /\\ \\ | | '_ \\| | | | '_ ` _ \\ ")
    print("  / ____ \\| | |_) | |_| | | | | | |                     _       _   _ ")
    print(" /_/    \\_\\_|_.__/ \\__,_|_| |_| |_|                    | |     | | (_)")
    print("  _ __ ___  ___ ___  _ __ ___  _ __ ___   ___ _ __   __| | __ _| |_ _  ___  _ __")
    print(" | '__/ _ \\/ __/ _ \\| '_ ` _ \\| '_ ` _ \\ / _ \\ '_ \\ / _` |/ _` | __| |/ _ \\| '_ ")
    print(" | | |  __/ (_| (_) | | | | | | | | | | |  __/ | | | (_| | (_| | |_| | (_) | | | |")
    print(" |_|  \\___|\\___\\___/|_|_|_| |_|_| |_| |_|\\___|_| |_|\\__,_|\\__,_|\\__|_|\\___/|_| |_|")
    print("                     | |   (_) ")
    print("  _ __ ___   __ _  ___| |__  _ _ __   ___ ")
    print(" | '_ ` _ \\ / _` |/ __| '_ \\| | '_ \\ / _ ")
    print(" | | | | | | (_| | (__| | | | | | | |  __/ ")
    print(" |_| |_| |_|\\__,_|\\___|_| |_|_|_| |_|\\___| ")





def select_type():
    pass









main()
