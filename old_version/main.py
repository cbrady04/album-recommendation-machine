from new_version import album_data
import time

def main():
    #Display welcome screen
    display_welcome()
    time.sleep(1)


    #What mood are you in? Start typing... (search bar - drop-down box)
    user_name = input("What is your name? ")
    print("Welcome to my album recommendation machine, " + user_name.title() + "!")
    time.sleep(1)

    while True:


        rec_type = select_type()

        time.sleep(1)

        if rec_type == "mood":
            target_mood = matching_type("mood")
            for album in album_data.album_data:
                if target_mood in album["Moods"]:
                    display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])

        elif rec_type == "genre":
            target_genre = matching_type("genre")
            for album in album_data.album_data:
                if album["Genre"] == target_genre:
                    display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])

        exit = input("\nWould you like another recommendation? (y/n) \n")
        if exit.lower() == "n" or exit.lower() == "no":
            break



def matching_type(rec_type):
    available_types = []
    if rec_type == "genre":
        for album in album_data.album_data:
            if album['Genre'] not in available_types:
                available_types.append(album['Genre'])

    elif rec_type == "mood":
        for album in album_data.album_data:
            for mood in album['Moods']:
                if mood not in available_types:
                    available_types.append(mood)

    print("Great! What kind of " + rec_type.lower() + " are you after? ")

    while True:
        starting = input("Enter the first few letters and I'll show you what's available... ")
        matching_types = [rec_type for rec_type in available_types if rec_type.lower().startswith(starting.lower())]

        if starting.lower() in [genre.lower() for genre in available_types]:
            # Exact match found — return immediately
            return next(rec_type for rec_type in available_types if rec_type.lower() == starting.lower())

        print("Options: " + ", ".join(matching_types) if matching_types else "No matches found.")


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
    print("                      | |   (_) ")
    print("  _ __ ___   __ _  ___| |__  _ _ __   ___ ")
    print(" | '_ ` _ \\ / _` |/ __| '_ \\| | '_ \\ / _ ")
    print(" | | | | | | (_| | (__| | | | | | | |  __/ ")
    print(" |_| |_| |_|\\__,_|\\___|_| |_|_|_| |_|\\___| ")





def select_type():
    rec_type = None

    while rec_type == None:
        rec_input = input("Would you like me to recommend based on mood or genre? ")
        if rec_input.lower().startswith("m"):
            rec_type = "mood"
        elif rec_input.lower().startswith("g"):
            rec_type = "genre"
        else:
            print("Please enter either mood or genre. ")

    return rec_type


if __name__ == "__main__":
    main()
