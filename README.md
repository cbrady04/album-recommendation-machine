# Album recommendation machine

Recommends one of my favourite albums based on how you feel.

![The mood map, with a needle on it and the closest albums picked out](docs/feel.jpg)

## Switch it on

You need Python 3.10 or newer, and nothing else.

```bash
python3 -m album_machine
```

It opens in your browser and runs entirely on your own computer. On Windows, type `python` instead of `python3`.

## What it does

- **Feel**: every album has a place on a map, from heavy to light and from still to charged. Click or drag to put the needle where you are.
- **Moods**: pick one or more mood words. If few albums match exactly, it suggests ones that come close.
- **Journey**: say how you feel and how you'd like to feel, and get albums to take you there in order.
- **More like this**: albums by other artists that feel like the one you're looking at.

You can narrow any of these by genre and decade, and hide albums you've already heard.

![A journey from melancholy to joyful, drawn across the map](docs/journey.jpg)

The sleeves aren't the real covers. The machine draws them from each album's moods.

## In the terminal

```bash
python3 -m album_machine mood melancholy warm
python3 -m album_machine like "kid a"
python3 -m album_machine journey angsty calm -n 6
python3 -m album_machine best --genre jazz --decade 1960
python3 -m album_machine surprise
```

The first few letters of a mood or genre are enough. Add `--help` to see everything.

## Make it yours

- **Albums** are in `album_machine/data/albums.json`. Add a line with a new `#` and it appears on the map.
- **Moods** are in `album_machine/moodmap.py`, each with its place on the map. Move any that feel wrong to you. A new mood word needs a place there before an album can use it.

Then check that everything still fits together:

```bash
python3 -m unittest
```

## Earlier versions

Both still run, and share the same albums.

```bash
python3 -m old_version.main
python3 -m new_version.album_recommenderUI
```

The first is the original text version. The second is the tkinter one, which needs Python 3.12 or newer with tkinter.
