import album_data

def main():
    #Display welcome screen
    print("Welcome to ")




    #What mood are you in? Start typing... (search bar - drop-down box)
    user_name = input("What is your name? ")
    print("Welcome to my album recommendation machine, " + user_name.title() + "!")
    print("I recommend based on mood or genre - all you have to do is type in the first few letters!")
    type = None

    while type == None:
        rec_input = input("Would you like me to recommend based on mood or genre? ")
        if rec_input[0].lower() == "m":
            type = "mood"
        elif rec_input[0].lower() == "g":
            type = "genre"
        else:
            print("Please enter either mood or genre. ")

    if type == "mood":
        moods = []
        for album in album_data.album_data:
            moods.append(album["Mood"])
        print("Great! What kind of mood are you in? ")
        found = False
        while found != True:
            starting = input("Enter the first few letters and I'll show you what's available... ")
            matching_moods = []
            for mood in moods:
                if mood.lower().startswith(starting.lower()) and mood not in matching_moods:
                    matching_moods.append(mood)
                elif mood.lower() == starting.lower():
                    target_mood = mood
                    found = True
                    break
            print("Options: " + ", ".join(matching_moods))


        matching_albums = []
        for album in album_data.album_data:
            if album["Mood"] == target_mood:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])


    elif type == "genre":
        genres = []
        for album in album_data.album_data:
            genres.append(album["Genre"])
        print("Great! What kind of genre are you after? ")
        found = False
        while found != True:
            starting = input("Enter the first few letters and I'll show you what's available... ")
            matching_genres = []
            for genre in genres:
                if genre.lower().startswith(starting.lower()) and genre not in matching_genres:
                    matching_genres.append(genre)
                elif genre.lower() == starting.lower():
                    target_genre = genre
                    found = True
                    break
            print("Options: " + ",".join(matching_genres))

        matching_albums = []
        for album in album_data.album_data:
            if album["Mood"] == target_genre:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])



def display_album(title, genre, year, artist):
    print("-------------------------")
    print("Title: " + title)
    print("Artist: " + artist)
    print("Year: " + str(year))
    print("Genre: " + genre)
    print("-------------------------")





    #Displays possible albums - with album art?



main()












