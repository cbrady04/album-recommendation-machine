"""The machine on the command line."""

import argparse
import sys

from album_machine.catalogue import Catalogue
from album_machine.moodmap import MOODS
from album_machine.recommender import Filters, Recommender
from album_machine.server import serve


class NoMatch(Exception):
    """What was typed doesn't lead anywhere. The message says what to try instead."""


def find(typed, options, kind):
    """Finish a word from its first few letters, like v1 did."""
    typed = typed.casefold()
    exact = [option for option in options if option.casefold() == typed]
    if exact:
        return exact[0]
    matches = [option for option in options if option.casefold().startswith(typed)]
    if len(matches) == 1:
        return matches[0]
    if matches:
        raise NoMatch(f'"{typed}" could be: {", ".join(matches)}')
    raise NoMatch(f'No {kind} starts with "{typed}". Try: {", ".join(options)}')


def show(picks, heading, numbered=False):
    if not picks:
        raise NoMatch("Nothing fits all of that. Try fewer filters.")
    print(f"\n{heading}\n")
    for i, pick in enumerate(picks, 1):
        album = pick.album
        print(f"  {f'{i}. ' if numbered else ''}{album}")
        print(f"  {'   ' if numbered else ''}{album.genre} · {pick.why}\n")


def build_parser():
    filters = argparse.ArgumentParser(add_help=False)
    filters.add_argument("-g", "--genre", help="only this genre")
    filters.add_argument("-d", "--decade", type=int, help="only this decade, such as 1970")

    listing = argparse.ArgumentParser(add_help=False)
    listing.add_argument("-n", "--count", type=positive, default=5, help="how many albums (default 5)")

    parser = argparse.ArgumentParser(
        prog="album-machine", description="Recommends an album based on how you feel."
    )
    commands = parser.add_subparsers(dest="command", metavar="command")
    parser.set_defaults(command="play", port=8100, no_browser=False)

    play = commands.add_parser("play", help="open the machine in your browser (the default)")
    play.add_argument("-p", "--port", type=int, default=8100)
    play.add_argument("--no-browser", action="store_true", help="just print the address")

    mood = commands.add_parser("mood", parents=[filters, listing], help="albums that fit one or more moods")
    mood.add_argument("moods", nargs="+", metavar="mood")

    best = commands.add_parser("best", parents=[filters, listing], help="the best rated albums")
    best.set_defaults(moods=[])

    like = commands.add_parser("like", parents=[filters, listing], help="albums that feel like one you know")
    like.add_argument("album", nargs="+", help="part of its title or artist")

    journey = commands.add_parser(
        "journey", parents=[filters, listing], help="a listening order from one mood to another"
    )
    journey.add_argument("start", help="how you feel now")
    journey.add_argument("end", help="how you'd like to feel")

    commands.add_parser("surprise", parents=[filters], help="one album, picked at random")
    commands.add_parser("moods", help="list every mood")
    commands.add_parser("genres", help="list every genre")
    return parser


def positive(text):
    number = int(text)
    if number < 1:
        raise ValueError
    return number


def run(args):
    if args.command == "play":
        try:
            serve(args.port, open_browser=not args.no_browser)
        except OSError as problem:
            raise NoMatch(f"Can't use port {args.port} ({problem.strerror}). Try --port 8101.")
        return

    catalogue = Catalogue.load()
    machine = Recommender(catalogue)

    if args.command == "moods":
        print("\n".join(sorted(MOODS)))
        return
    if args.command == "genres":
        print("\n".join(catalogue.genres))
        return

    filters = Filters(
        genre=find(args.genre, catalogue.genres, "genre") if args.genre else None,
        decade=args.decade // 10 * 10 if args.decade is not None else None,
    )
    if args.command in ("mood", "best"):
        moods = [find(mood, sorted(MOODS), "mood") for mood in args.moods]
        heading = f"For when you feel {' + '.join(moods).lower()}:" if moods else "The best rated:"
        show(machine.match(moods, args.count, filters), heading)
    elif args.command == "like":
        text = " ".join(args.album)
        found = catalogue.search(text)
        if not found:
            raise NoMatch(f'No album or artist matches "{text}".')
        show(machine.like(found[0], args.count, filters), f"If you like {found[0]}:")
    elif args.command == "journey":
        start = find(args.start, sorted(MOODS), "mood")
        end = find(args.end, sorted(MOODS), "mood")
        picks = machine.journey(MOODS[start], MOODS[end], args.count, filters)
        show(picks, f"From {start.lower()} to {end.lower()}:", numbered=True)
    elif args.command == "surprise":
        pick = machine.surprise(filters)
        show([pick] if pick else [], "Put this on:")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except NoMatch as problem:
        sys.exit(str(problem))
