import os
import sys


def _option(flag, env, default):
    """Value of `flag N` / `flag=N` on the command line, else the env variable, else default."""
    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == flag and i + 1 < len(args):
            return args[i + 1]
        if arg.startswith(flag + "="):
            return arg.split("=", 1)[1]
    return os.environ.get(env, default)


def camera_index(default=0):
    """Camera index from `--camera N` on the command line, else BALLOON_CAMERA, else default."""
    return int(_option("--camera", "BALLOON_CAMERA", default))


def beach_mode(default="loose"):
    """`--beach-mode loose` (default) counts a ball touching the wall even while someone
    holds it or stands next to it, at the cost of some pops from carrying the ball along
    the wall. `--beach-mode strict` (or BALLOON_BEACH_MODE=strict) ignores a ball joined
    to a person. `--beach-mode bounce` finds hits from the ball's bounce alone (bounce_ball.py),
    for when the projector shines straight at the wall and the ball hides its own shadow."""
    return str(_option("--beach-mode", "BALLOON_BEACH_MODE", default)).lower()


def theme(default="normal"):
    """`--theme halloween` (or BALLOON_THEME=halloween) adds coins, ghosts, bats and
    spiders (halloween.py) and leaves out the game's own background music."""
    return str(_option("--theme", "BALLOON_THEME", default)).lower()


def ball_type(default="color"):
    """`--ball beach` (or BALLOON_BALL=beach) uses the beach-ball impact detector
    (beach_ball.py) instead of the blue/yellow colour trackers."""
    return str(_option("--ball", "BALLOON_BALL", default)).lower()


def learn_mode(default="off"):
    """`--learn numbers|lower|upper|mix` (or BALLOON_LEARN) starts with number/letter rounds
    on (learning.py); the menu's "Learn" row changes it."""
    value = str(_option("--learn", "BALLOON_LEARN", default)).lower()
    return value if value in ("numbers", "lower", "upper", "mix") else "off"


def _flag(flag, env, default):
    """True for a bare `flag` (or `flag on`/`flag=1`), else the env variable, else default."""
    args = sys.argv[1:]
    value = _option(flag, env, None)
    if value is None or value.startswith("--"):
        if flag in args:
            return True
        return default if value is None else False
    return str(value).lower() in ("1", "on", "true", "yes")


def learn_hidden(default=False):
    """`--learn-hidden` (or BALLOON_LEARN_HIDDEN=1) hides the round's number/letter, so
    players go by the voice alone. The menu's "Answer" row changes it."""
    return _flag("--learn-hidden", "BALLOON_LEARN_HIDDEN", default)


def superpop(default=False):
    """`--superpop` (or BALLOON_SUPERPOP=1) turns on Super stars: hitting one gives a few
    seconds in which every hit also pops the balloons around it. The menu's "Super pop" row
    changes it."""
    return _flag("--superpop", "BALLOON_SUPERPOP", default)
