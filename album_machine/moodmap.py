"""A map of moods.

Every mood word has a place on a map. Left to right runs from heavy to light,
bottom to top from still to charged, both from -1 to 1. An album sits in the
middle of its moods, so albums that feel alike end up near each other.

The positions are judgement calls. Change them to suit your own ears.
"""

import math

MOODS = {
    # Heavy and charged
    "Angsty": (-0.70, 0.60), "Raw": (-0.50, 0.55), "Defiant": (-0.35, 0.75),
    "Rebellious": (-0.20, 0.85), "Gritty": (-0.60, 0.40), "Aggressive": (-0.75, 0.95),
    "Intense": (-0.50, 0.80), "Urgent": (-0.35, 0.90), "Chaotic": (-0.60, 1.00),
    "Dramatic": (-0.25, 0.50), "Streetwise": (-0.30, 0.35), "Dark": (-0.90, 0.15),
    "Conscious": (-0.20, 0.15),
    # Light and charged
    "Energetic": (0.50, 0.90), "Powerful": (0.10, 0.80), "Bold": (0.15, 0.65),
    "Electric": (0.30, 0.95), "Thrilling": (0.40, 1.00), "Danceable": (0.75, 0.75),
    "Euphoric": (0.95, 0.85), "Triumphant": (0.70, 0.70), "Funky": (0.65, 0.55),
    "Upbeat": (0.85, 0.60), "Vibrant": (0.75, 0.65), "Epic": (0.20, 0.75),
    "Empowered": (0.40, 0.55), "Empowering": (0.50, 0.55), "Confident": (0.40, 0.40),
    "Ambitious": (0.35, 0.50), "Uplifting": (0.85, 0.40), "Joyful": (1.00, 0.50),
    "Passionate": (0.15, 0.50), "Groovy": (0.65, 0.30), "Rhythmic": (0.50, 0.55),
    "Playful": (0.75, 0.30), "Whimsical": (0.70, 0.15), "Quirky": (0.55, 0.25),
    "Eclectic": (0.20, 0.30), "Theatrical": (0.10, 0.45), "Imaginative": (0.40, 0.15),
    "Experimental": (-0.10, 0.30), "Psychedelic": (0.05, 0.40), "Cool": (0.35, 0.05),
    # Heavy and still
    "Melancholy": (-0.80, -0.50), "Sad": (-0.95, -0.55), "Heartbroken": (-0.95, -0.25),
    "Moody": (-0.65, -0.20), "Mysterious": (-0.50, -0.15), "Abstract": (-0.25, -0.05),
    "Emotional": (-0.45, -0.05), "Vulnerable": (-0.60, -0.40), "Bittersweet": (-0.35, -0.35),
    "Introspective": (-0.40, -0.65), "Reflective": (-0.20, -0.60), "Thoughtful": (-0.05, -0.55),
    "Poetic": (-0.10, -0.40), "Storytelling": (0.05, -0.30), "Otherworldly": (-0.10, -0.20),
    "Atmospheric": (-0.15, -0.70), "Ethereal": (0.00, -0.75),
    # Light and still
    "Nostalgic": (0.10, -0.40), "Sentimental": (0.05, -0.50), "Dreamy": (0.20, -0.75),
    "Warm": (0.65, -0.45), "Comforting": (0.70, -0.65), "Earthy": (0.30, -0.45),
    "Chill": (0.45, -0.80), "Laid-Back": (0.55, -0.55), "Smooth": (0.50, -0.40),
    "Calm": (0.40, -0.95), "Peaceful": (0.60, -0.95), "Meditative": (0.15, -1.00),
    "Spiritual": (0.30, -0.65), "Soulful": (0.30, -0.10), "Sensual": (0.35, -0.20),
    "Sophisticated": (0.35, -0.35), "Hopeful": (0.65, 0.05), "Optimistic": (0.80, 0.20),
}

# Averaging four moods pulls every album towards the middle, so spread them out again.
SPREAD = 1.45
# Albums with the same moods would sit on top of each other without this.
MIN_GAP = 0.13


def distance(a, b):
    return math.dist(a, b)


def middle_of(moods):
    """The point in the middle of these moods."""
    points = [MOODS[mood] for mood in moods]
    return (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))


def nearest_moods(point, count=3):
    """The mood words closest to a point."""
    return sorted(MOODS, key=lambda mood: distance(MOODS[mood], point))[:count]


def place_albums(albums):
    """Work out where every album goes: {album number: (x, y)}."""
    centres = [middle_of(album.moods) for album in albums]
    if not centres:
        return {}
    mean_x = sum(x for x, _ in centres) / len(centres)
    mean_y = sum(y for _, y in centres) / len(centres)
    spots = [[(x - mean_x) * SPREAD, (y - mean_y) * SPREAD] for x, y in centres]
    _push_apart(spots)
    return {album.number: (round(x, 3), round(y, 3)) for album, (x, y) in zip(albums, spots)}


def _push_apart(spots, rounds=300):
    """Nudge neighbours away from each other until none are closer than MIN_GAP."""
    for _ in range(rounds):
        moved = False
        for i, a in enumerate(spots):
            for j in range(i + 1, len(spots)):
                b = spots[j]
                dx, dy = b[0] - a[0], b[1] - a[1]
                gap = math.hypot(dx, dy)
                if gap >= MIN_GAP - 0.001:
                    continue
                if gap < 1e-6:
                    # Exactly on top of each other: pick a direction, the same one every time
                    dx, dy, gap = math.cos(i * 2.4), math.sin(i * 2.4), 1
                push = (MIN_GAP - math.hypot(b[0] - a[0], b[1] - a[1])) / 2
                a[0] -= dx / gap * push
                a[1] -= dy / gap * push
                b[0] += dx / gap * push
                b[1] += dy / gap * push
                moved = True
        for spot in spots:
            spot[0] = max(-1, min(1, spot[0]))
            spot[1] = max(-1, min(1, spot[1]))
        if not moved:
            break
