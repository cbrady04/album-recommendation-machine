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
        target_mood = matching_data('mood')
        for album in album_data.album_data:
            if album["Mood"] == target_mood:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])

    elif type == "genre":
        target_genre= matching_data('genre')
        for album in album_data.album_data:
            if album["Mood"] == target_genre:
                display_album(album["Title"], album["Genre"], album["Year"], album["Artist"])




def matching_data(type):
    available_types = []
    for album in album_data.album_data:
        available_types.append(album[type.title()])
    print("Great! What kind of " + type + " are you after? ")
    found = False
    while found != True:
        starting = input("Enter the first few letters and I'll show you what's available... ")
        matching = []
        for type in available_types:
            if type.lower().startswith(starting.lower()) and type not in matching:
                matching.append(type)
            elif type.lower() == starting.lower():
                target = type
                found = True
                break
        print("Options: " + ", ".join(matching))
    return target

def display_album(title, genre, year, artist):
    print("-------------------------")
    print("Title: " + title)
    print("Artist: " + artist)
    print("Year: " + str(year))
    print("Genre: " + genre)
    print("-------------------------")

def display_welcome():
    pass




def select_type():
    pass









main()












