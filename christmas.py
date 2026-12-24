"""Christmas artwork, drawn with pale fills for the punch-balloon camera mode."""
import random
import pygame


def balloon_skin(color, balloon_type, size):
    """Choose a festive silhouette while retaining the balloon's colour outline."""
    s = size / 200
    img = pygame.Surface((size, size), pygame.SRCALPHA)
    def p(points):
        return [(int(x*s), int(y*s)) for x, y in points]
    def rect(x, y, w, h):
        return pygame.Rect(int(x*s), int(y*s), int(w*s), int(h*s))
    def line(c, points, width=4):
        pygame.draw.lines(img, c, False, p(points), max(1, int(width*s)))
    pale, white, grey = (235, 235, 235), (255, 255, 255), (135, 135, 135)
    kind = random.choice(('heart', 'ornament', 'santa', 'present'))
    line(grey, [(100, 160), (94, 197)], 2)
    if kind == 'heart':
        pts = [(100, 157), (33, 93), (25, 65), (32, 39), (48, 27), (70, 27), (100, 51), (130, 27), (152, 27), (168, 39), (175, 65), (167, 93)]
        pygame.draw.polygon(img, pale, p(pts))
        pygame.draw.polygon(img, color, p(pts), max(3, int(6*s)))
        line(white, [(48, 54), (57, 43), (69, 44)], 5)
    elif kind == 'ornament':
        pygame.draw.ellipse(img, pale, rect(28, 35, 144, 132))
        pygame.draw.ellipse(img, color, rect(28, 35, 144, 132), max(3, int(6*s)))
        pygame.draw.rect(img, grey, rect(82, 23, 36, 15), max(2, int(3*s)))
        line(color, [(39, 90), (62, 101), (85, 90), (108, 101), (131, 90), (160, 101)], 4)
        pygame.draw.ellipse(img, white, rect(49, 53, 24, 35))
    elif kind == 'present':
        pygame.draw.rect(img, pale, rect(34, 55, 132, 107), border_radius=max(1, int(8*s)))
        pygame.draw.rect(img, color, rect(34, 55, 132, 107), max(3, int(6*s)), border_radius=max(1, int(8*s)))
        line(color, [(100, 55), (100, 161)], 6)
        line(color, [(35, 94), (165, 94)], 6)
        line(color, [(100, 55), (72, 29), (57, 31), (60, 46), (100, 55), (128, 29), (143, 31), (140, 46), (100, 55)], 5)
    else:
        pygame.draw.ellipse(img, pale, rect(29, 37, 142, 130))
        pygame.draw.ellipse(img, color, rect(29, 37, 142, 130), max(3, int(6*s)))
        pygame.draw.ellipse(img, white, rect(48, 91, 104, 67))
        pygame.draw.ellipse(img, (244, 220, 211), rect(59, 67, 82, 56))
        for x in (80, 120):
            pygame.draw.circle(img, grey, (int(x*s), int(88*s)), max(2, int(4*s)))
        pygame.draw.polygon(img, pale, p([(42, 65), (85, 13), (142, 50)]))
        line(color, [(42, 65), (85, 13), (142, 50)], 5)
        line(white, [(42, 65), (142, 50)], 9)
        pygame.draw.circle(img, white, (int(85*s), int(14*s)), max(2, int(9*s)))
    if balloon_type == 'bonus':
        pygame.draw.circle(img, grey, (int(100*s), int(105*s)), max(2, int(18*s)), max(1, int(2*s)))
    return img


class ChristmasLayer:
    """A small, non-interactive sleigh and reindeer fly across during play."""
    def __init__(self, width):
        self.width = width
        self.x = -450

    def update(self, state):
        if state == 'playing':
            self.x += 2
            if self.x > self.width + 450:
                self.x = -450

    def draw(self, surface, state):
        if state not in ('playing', 'paused'):
            return
        x, y = int(self.x), 125
        grey, red, white = (145, 145, 145), (205, 100, 105), (245, 245, 245)
        # Sleigh, Santa, runners and reins. The team is decorative, never a hit target.
        pygame.draw.polygon(surface, (235, 225, 225), [(x, y), (x+135, y), (x+115, y+48), (x+25, y+48)])
        pygame.draw.lines(surface, red, False, [(x, y), (x+25, y+48), (x+115, y+48), (x+135, y)], 5)
        pygame.draw.lines(surface, grey, False, [(x+12, y+57), (x+120, y+57), (x+145, y+45)], 4)
        pygame.draw.circle(surface, white, (x+65, y-17), 24)
        pygame.draw.circle(surface, (244, 220, 211), (x+65, y-24), 15)
        pygame.draw.polygon(surface, (225, 205, 205), [(x+47, y-33), (x+58, y-61), (x+80, y-37)])
        pygame.draw.lines(surface, red, False, [(x+47, y-33), (x+58, y-61), (x+80, y-37)], 3)
        pygame.draw.line(surface, grey, (x+130, y+12), (x+200, y-2), 2)
        pygame.draw.ellipse(surface, (226, 218, 210), (x+195, y-22, 85, 44))
        pygame.draw.ellipse(surface, grey, (x+195, y-22, 85, 44), 3)
        pygame.draw.ellipse(surface, (226, 218, 210), (x+267, y-42, 39, 35))
        pygame.draw.ellipse(surface, grey, (x+267, y-42, 39, 35), 3)
        for dx in (210, 258):
            pygame.draw.line(surface, grey, (x+dx, y+15), (x+dx-12, y+38), 4)
        for dx in (278, 292):
            pygame.draw.lines(surface, grey, False, [(x+dx, y-39), (x+dx-4, y-58), (x+dx+4, y-65)], 3)
