"""Number and letter rounds (`--learn numbers|lower|upper|mix`, or the "Learn" row on the menu).

Every balloon carries a number (1-9), a lowercase letter or a capital letter. Each round
(ROUND_SECONDS long) a voice names one of them, and only balloons with that one can be
popped; a ball hitting any other balloon pushes it away, costs points, and the voice says
what it was. About TARGET_SHARE of the balloons carry the round's answer, the rest anything
else from the set. A balloon keeps its label for life: when the round changes, new balloons
carry the new answer more often until the share on screen is back to TARGET_SHARE. The
answer also shows at the top of the screen, unless it is hidden (the
"Answer: Hide" menu row or --learn-hidden), so players go by the voice alone; R says it again.

Labels are underlined so a balloon that twirls upside down after a near miss still reads
the right way (6 and 9, b and q, d and p, n and u).

Wrong hits cost points so that hitting at random comes out even. If a fraction p of the
balloons on screen are right, a random hit is right with chance p, so a wrong hit costs
the balloon's points times p / (1 - p) (one point when half are right). Scores are whole
numbers, so each team's fraction of a point is carried to its next wrong hit; over a game,
random hitting gains less than one point. Combos reset on a wrong hit.

Speech uses Windows' built-in voice (SAPI through pywin32, else PowerShell's
System.Speech), `say` on macOS, or `espeak` on Linux; with none of them the rounds still
work, silently.
"""
import logging
import os
import queue
import random
import shutil
import string
import subprocess
import sys
import threading

import pygame

logger = logging.getLogger("BalloonGame")

WIDTH = 1920  # the game's virtual screen width (game.py)

ROUND_SECONDS = 30
TARGET_SHARE = 0.5        # fraction of balloons that carry the round's answer
REMIND_EVERY = 10         # seconds between spoken reminders of the answer
WRONG_TALK_GAP = 2.5      # seconds: at most one "That's a 3" per this long
MAX_TARGET_CHANCE = 0.85  # most often a new balloon gets the answer while the screen catches up
MAX_PENALTY_RATIO = 3.0   # cap on p / (1 - p) (reached when 3 in 4 balloons on screen are right)
WRONG_HIT_GAP = 1.0       # seconds before the same balloon can cost points again
MATCH_ONLY = False        # True: only the answer pops and others cost points (the first version);
                          # False: every balloon pops, and the answer is worth MATCH_POINTS times as much
MATCH_POINTS = 5

NUMBER_WORDS = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five",
                "6": "six", "7": "seven", "8": "eight", "9": "nine"}
# Spelled out so every voice says the letter's name ("a" alone is read as "uh")
LETTER_NAMES = dict(zip(string.ascii_lowercase, [
    "ay", "bee", "see", "dee", "ee", "eff", "jee", "aitch", "eye", "jay", "kay", "el", "em",
    "en", "oh", "pee", "cue", "are", "ess", "tee", "you", "vee", "double you", "ex", "why", "zee"]))

# In the mix, leave out symbols that differ from another only by size (c/C, o/O, ...) or
# look alike (l, I and 1), since balloon sizes vary
_SAME_SHAPE = set("cosuvwxz")
SETS = {
    "numbers": list("123456789"),
    "lower": list(string.ascii_lowercase),
    "upper": list(string.ascii_uppercase),
    "mix": (list("123456789")
            + [c for c in string.ascii_lowercase if c not in _SAME_SHAPE and c != "l"]
            + [c for c in string.ascii_uppercase if c.lower() not in _SAME_SHAPE and c != "I"]),
}
MENU_CHOICES = [("off", "Off"), ("numbers", "1-9"), ("lower", "abc"), ("upper", "ABC"), ("mix", "Mix")]

GLYPH = (70, 25, 110)     # dark purple, not near-black (the beach-ball detector looks for dark shadows)
BADGE = (255, 255, 255)
RING = {(255, 0, 0): (200, 40, 40), (0, 255, 0): (40, 150, 60)}


def spoken(label):
    """How the voice names a label: "seven", "lowercase bee", "capital bee"."""
    if label.isdigit():
        return NUMBER_WORDS[label]
    if label.islower():
        return "lowercase " + LETTER_NAMES[label]
    return "capital " + LETTER_NAMES[label.lower()]


def draw_label(img, label, team_color):
    """Draw `label` on a white, underlined badge in the middle of a balloon image."""
    w, h = img.get_size()
    cx, cy, r = w // 2, int(h * 0.48), int(min(w, h) * 0.30)
    pygame.draw.circle(img, BADGE, (cx, cy), r)
    pygame.draw.circle(img, RING.get(tuple(team_color), tuple(team_color)), (cx, cy), r, max(3, r // 9))
    font = pygame.font.Font(None, int(r * 2.0))
    glyph = font.render(label, True, GLYPH)
    rect = glyph.get_rect(center=(cx, cy - r * 0.08))
    img.blit(glyph, rect)
    bar_w = max(rect.width, int(r * 0.7))
    pygame.draw.rect(img, GLYPH, (cx - bar_w // 2, int(cy + r * 0.52), bar_w, max(4, r // 9)),
                     border_radius=3)


class Speaker:
    """Speaks in a background thread so the game never waits on the voice."""

    def __init__(self):
        self.q = queue.Queue()
        self.busy = False
        threading.Thread(target=self._run, daemon=True, name="speaker").start()

    def say(self, text, interrupt=False):
        """Speak `text`. Unless `interrupt`, it is dropped while something else is being said."""
        if not interrupt and (self.busy or not self.q.empty()):
            return False
        if interrupt:
            while not self.q.empty():
                try:
                    self.q.get_nowait()
                except queue.Empty:
                    break
        self.busy = True
        self.q.put((text, interrupt))
        return True

    def _run(self):
        speak, is_busy = self._engine()
        while True:
            try:
                text, interrupt = self.q.get(timeout=0.1)
            except queue.Empty:
                self.busy = is_busy()
                continue
            try:
                speak(text, interrupt)
            except Exception as e:  # never let speech take the game down
                logger.warning(f"Speech failed: {e}")

    @staticmethod
    def _engine():
        """(speak(text, interrupt), is_busy()) for the best voice on this computer."""
        if sys.platform == "win32":
            try:
                import pythoncom
                import win32com.client
                pythoncom.CoInitialize()
                voice = win32com.client.Dispatch("SAPI.SpVoice")
                voice.Rate = -1  # a little slower, for kids
                # 1 = speak asynchronously, 2 = cut off whatever is being said
                return (lambda t, i: voice.Speak(t, 1 | (2 if i else 0)),
                        lambda: voice.Status.RunningState == 2)
            except Exception as e:
                logger.info(f"SAPI voice unavailable ({e}); trying PowerShell")
        if sys.platform == "win32":
            script = ("Add-Type -AssemblyName System.Speech; $s = New-Object "
                      "System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = -1; $s.Speak('{}')")
            cmd = lambda t: ["powershell", "-NoProfile", "-Command", script.format(t.replace("'", "''"))]
        elif sys.platform == "darwin" and shutil.which("say"):
            cmd = lambda t: ["say", t]
        elif shutil.which("espeak"):
            cmd = lambda t: ["espeak", t]
        else:
            logger.warning("No text-to-speech found; rounds will be silent")
            return (lambda t, i: None), (lambda: False)
        proc = [None]
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)

        def speak(text, interrupt):
            if interrupt and proc[0] is not None and proc[0].poll() is None:
                proc[0].kill()
            proc[0] = subprocess.Popen(cmd(text), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                       creationflags=flags)
        return speak, (lambda: proc[0] is not None and proc[0].poll() is None)


_speaker = None


def shared_speaker():
    """One Speaker (and voice thread) for the whole game, however often the menu changes."""
    global _speaker
    if _speaker is None:
        _speaker = Speaker()
    return _speaker


CHOICE_WORDS = {"numbers": "Numbers!", "lower": "Lowercase letters!", "upper": "Capital letters!",
                "mix": "Numbers and letters!"}


class LearnRounds:
    """Rounds of "pop only this number/letter" on top of any game mode."""

    def __init__(self, kind, fps=60):
        self.kind = kind
        self.symbols = SETS[kind]
        self.fps = fps
        self.speaker = shared_speaker()
        self.target = None
        self.frames_left = 0
        self.round = 0
        self.last_wrong_talk = -999
        self.frame = 0
        self.debt = {}            # team -> fraction of a point owed from wrong hits
        self.hidden = False       # don't show the answer: go by the voice alone
        self.font = pygame.font.Font(None, 40)
        self.big_font = pygame.font.Font(None, 150)

    # ---- labels
    def share(self, balloons):
        """Fraction of the labelled balloons in `balloons` that carry the answer (None if none)."""
        labels = [b.label for b in balloons if getattr(b, "label", None) is not None]
        if not labels:
            return None
        return sum(label == self.target for label in labels) / len(labels)

    def pick_label(self, balloons=()):
        """Label for a new balloon: the answer about TARGET_SHARE of the time, more often while
        the balloons already up (`balloons`) have fewer than that, e.g. after the round changed."""
        chance = TARGET_SHARE
        now = self.share(balloons)
        if now is not None:
            chance = min(MAX_TARGET_CHANCE, max(0.0, 2 * TARGET_SHARE - now))
        if self.target is not None and random.random() < chance:
            return self.target
        others = [s for s in self.symbols if s != self.target]
        return random.choice(others)

    def label(self, balloon, balloons=()):
        balloon.set_label(self.pick_label(balloons), draw_label)

    def accepts(self, balloon):
        """May a hit pop this balloon? Every balloon, unless MATCH_ONLY."""
        return not MATCH_ONLY or getattr(balloon, "label", None) in (None, self.target)

    def is_match(self, balloon):
        """The balloon carries this round's answer."""
        return self.target is not None and getattr(balloon, "label", None) == self.target

    def cheer(self, before="Yes!"):
        """Say the answer back after it was popped ("Yes! Seven!", "Wow! Blue seven!")."""
        words = spoken(self.target)
        if before == "Yes!":
            words = words.capitalize()
        self.speaker.say(f"{before} {words}!", interrupt=True)

    # ---- rounds
    def start(self, game):
        """A new game started."""
        self.round = 0
        self.target = None
        self.frame = 0
        self.debt = {}
        self.new_round(game)

    def new_round(self, game):
        self.round += 1
        previous = self.target
        self.target = random.choice([s for s in self.symbols if s != previous])
        self.frames_left = ROUND_SECONDS * self.fps
        # Balloons already up keep their labels (changing them mid-air is confusing);
        # pick_label gives new ones the answer more often until the share is back up.
        self.speaker.say(f"Find {spoken(self.target)}!", interrupt=True)
        game.add_notification("Listen!" if self.hidden else f"Find {self.target}!", (120, 45, 175),
                              duration=120, position=(WIDTH // 2, 380))

    def repeat(self):
        """Say this round's answer again (R key)."""
        if self.target is not None:
            self.speaker.say(f"Find {spoken(self.target)}!", interrupt=True)

    def update(self, game):
        """Once per frame while playing."""
        self.frame += 1
        self.frames_left -= 1
        if self.frames_left <= 0:
            self.new_round(game)
        elif self.frames_left % (REMIND_EVERY * self.fps) == 0:
            self.speaker.say(spoken(self.target).capitalize() + "!")

    def penalty(self, balloon, balloons, team):
        """Points a wrong hit on `balloon` costs `team`: its points times p / (1 - p), p being the
        share of right balloons in `balloons`, with the team's fraction of a point carried over."""
        p = self.share(balloons) or 0.0
        ratio = MAX_PENALTY_RATIO if p >= 1 else min(MAX_PENALTY_RATIO, p / (1 - p))
        owed = self.debt.get(team, 0.0) + max(1, balloon.points) * ratio
        points = int(owed)
        self.debt[team] = owed - points
        return points

    def wrong_hit(self, balloon, game):
        """A ball hit a balloon that isn't this round's answer: it costs points (once per
        WRONG_HIT_GAP for the same balloon) and the voice says what it was."""
        if self.frame - getattr(balloon, "wrong_hit_frame", -10**9) < WRONG_HIT_GAP * self.fps:
            return
        balloon.wrong_hit_frame = self.frame
        x, y = balloon.rect.centerx, balloon.rect.centery
        game.add_notification(f"{balloon.label}", (150, 60, 200), duration=45, position=(x, y - 120))
        game.wrong_hit_penalty(balloon, self)
        if self.frame - self.last_wrong_talk >= WRONG_TALK_GAP * self.fps:
            self.last_wrong_talk = self.frame
            self.speaker.say(f"That's {spoken(balloon.label)}. Find {spoken(self.target)}!", interrupt=True)

    # ---- drawing
    def draw(self, surface):
        """The round's answer and time left, top centre."""
        if self.target is None:
            return
        w = surface.get_width()
        box = pygame.Rect(0, 0, 300, 210)
        box.midtop = (w // 2, 120)
        panel = pygame.Surface(box.size, pygame.SRCALPHA)
        panel.fill((255, 255, 255, 215))
        surface.blit(panel, box)
        pygame.draw.rect(surface, (120, 45, 175), box, 4, border_radius=16)
        title = self.font.render("Listen!" if self.hidden else ("Pop only" if MATCH_ONLY else "Find"), True,
                                 (120, 45, 175))
        surface.blit(title, title.get_rect(midtop=(box.centerx, box.top + 10)))
        if self.hidden:
            _draw_speaker_icon(surface, box.centerx, box.top + 105)
        else:
            glyph = self.big_font.render(self.target, True, GLYPH)
            g_rect = glyph.get_rect(center=(box.centerx, box.top + 108))
            surface.blit(glyph, g_rect)
            pygame.draw.rect(surface, GLYPH, (box.centerx - max(g_rect.width, 60) // 2, g_rect.bottom - 8,
                                              max(g_rect.width, 60), 7), border_radius=3)
        left = max(0.0, self.frames_left / (ROUND_SECONDS * self.fps))
        pygame.draw.rect(surface, (220, 210, 235), (box.left + 20, box.bottom - 26, box.width - 40, 12),
                         border_radius=6)
        pygame.draw.rect(surface, (120, 45, 175), (box.left + 20, box.bottom - 26, int((box.width - 40) * left), 12),
                         border_radius=6)


def _draw_speaker_icon(surface, cx, cy):
    """A loudspeaker with sound waves, for "listen" when the answer is hidden."""
    color = (120, 45, 175)
    pygame.draw.rect(surface, color, (cx - 62, cy - 16, 24, 32), border_radius=3)
    pygame.draw.polygon(surface, color, [(cx - 40, cy - 16), (cx - 8, cy - 42), (cx - 8, cy + 42), (cx - 40, cy + 16)])
    for i, r in enumerate((22, 42, 62)):
        rect = pygame.Rect(0, 0, 2 * r, 2 * r)
        rect.center = (cx - 8, cy)
        pygame.draw.arc(surface, color, rect, -0.8, 0.8, 7 - i)
