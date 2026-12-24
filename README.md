# Balloon Pop Game

An interactive augmented reality game where players use physical balls to pop virtual balloons projected onto a surface. The game uses computer vision to track ball movements and detect collisions with virtual balloons.

## Overview

Balloon Pop Game combines a projector and camera setup to create an engaging physical gaming experience. Players throw or roll colored balls (blue and yellow) at a projection surface to pop virtual balloons (red and green). The game features multiple modes, difficulty levels, and power-ups to enhance gameplay.


![alt text](ball_game.webp)

## Features

- **Physical Interaction**: Use real balls to interact with virtual elements
- **Multiple Game Modes**: Standard, Time Attack, Survival, and Cooperative
- **Difficulty Levels**: Easy, Normal, and Hard settings
- **Power-ups**: Special abilities like slow motion, double points, and chain reactions
- **Combo System**: Chain hits together for bonus points
- **Visual Effects**: Explosions, trails, sparkles and other visual feedback
- **Analytics**: Track player statistics and achievements
- **Calibration Wizard**: Easy setup process for different environments

## Prerequisites

- Python 3.6+
- A projector
- A webcam/camera
- Blue and yellow physical balls

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/balloon-pop-game.git
   cd balloon-pop-game
   ```

2. Install required dependencies:
   ```
   pip install opencv-python numpy pygame pyyaml
   ```

3. Run the calibration wizard (recommended for first use):
   ```
   python CalibrationWizard.py
   ```

4. Start the game:
   ```
   python main.py
   ```

## System Requirements

- **Projector**: Any projector with sufficient brightness for your environment
- **Camera**: Any webcam capable of at least 30 FPS at 720p resolution
- **Computer**: 
  - 64-bit Windows, macOS, or Linux
  - 8GB RAM recommended
  - Intel Core i5 or equivalent processor
  - Dedicated GPU recommended but not required

## Calibration

Before playing, you'll need to calibrate the system using the Calibration Wizard, which guides you through:

1. **Camera Setup**: Configure the camera to see the projection area
2. **Projector Calibration**: Define the corners of the projection area
3. **Color Calibration**: Sample the colors of your physical balls
4. **Ball Size Calibration**: Measure ball sizes at different points in the projection

To run the calibration:
```
python CalibrationWizard.py
```

## Game Modes

### Standard
Competitive mode where red and green players compete for the highest score over a fixed time period.

### Time Attack
Pop as many balloons as possible before time runs out. The spawn rate increases as time decreases.

### Survival
Balloons get progressively faster and more numerous over time. How long can you last?

### Cooperative
Work together to reach a target score before time runs out.

## Christmas theme

Run `python main.py --theme christmas` (or set `BALLOON_THEME=christmas`) for
Santa and Santa hat, ornament, heart, and present balloons, plus Santa's sleigh
and reindeer flying across the screen. These are visual skins: balloons retain
their normal scoring and hit areas; the sleigh is decorative. The theme works
with the learning and Super pop options and `--ball beach --beach-mode bounce4`.
The artwork uses pale fills and coloured outlines for the punch-balloon detector;
check detection on your own projector and camera before playing.

## Halloween theme

`python main.py --theme halloween` (or `BALLOON_THEME=halloween`) adds, on top of any mode:

- **Coins**: popped balloons throw out coins that fly to a counter in the bottom-left, each with a "ching".
- **"?" boxes**: four boxes across the middle; a hit pays out a coin (sometimes five), then the box turns brown
  for 8 seconds.
- **Power-ups**: some "?" boxes send out a mushroom (coins x2 for 12 s), a star (coins x3 for 10 s) or a green
  1-UP mushroom instead; hit it as it runs off. The power and its time left show next to the coin counter.
- **Pipes**: two green pipes along the bottom; a jack-o'-lantern peeks out now and then, and a hit pays coins.
- **Combos and 1-UPs**: three or more pops within 1.5 s of each other pay extra coins, and every 50 coins
  shouts "1-UP!".
- **Character balloons**: Mario and Peach on the red side; Bluigey (blue heeler face, green cap), Luigi and
  Bowser on the green side. They are drawn by `halloween.py`; to use your own pictures instead, put
  `mario.png`, `luigi.png`, `bluigey.png`, `peach.png` and `bowser.png` in `png/characters/` (git ignores that
  folder, so they stay on your computer).
- **Decorations**: shy ghosts that hide their eyes after a near miss (hit one for coins), bats, dangling
  spiders, cobwebs, costume-colour pennants, a spiky shell that rolls by now and then for a coin bonus, and the
  occasional shout ("Wahoo!", "For real life!").

The game's own background music is off with this theme, so music can play from elsewhere. Everything is drawn
on the normal white background, with nothing near-black and no true yellow (coins and boxes are orange-gold),
so the beach-ball detector does not mistake the decorations for a ball and its shadow.

## Numbers and letters, and Super pop

Three option rows sit under the game modes on the first menu, and work with every mode and theme:

- **Learn** (`Off`, `1-9`, `abc`, `ABC`, `Mix`; or `python main.py --learn numbers|lower|upper|mix`): every
  balloon carries a number or letter. Every 30 seconds a voice names one ("Find seven!", "Find lowercase bee!",
  "Find capital bee!"). Every balloon pops, but those carry 5 times the points, with a chime, a firework and
  the voice saying it back ("Yes! Seven!"); `MATCH_ONLY = True` in `learning.py` brings back the stricter rule
  where only those pop. About half the balloons carry the answer and the rest
  anything else from the set. A balloon keeps its label until it leaves the screen; after the answer changes,
  new balloons carry it more often until about half of those on screen do. With `MATCH_ONLY`, hitting a
  different one pushes it away, costs points, and the voice says what it was ("That's three. Find seven!"). The voice repeats the answer
  every 10 seconds, and `R` repeats it at any time. Labels are underlined so 6/9, b/q and d/p read the right
  way up. `Mix` leaves out letters that look the same in both cases (c, o, s, u, v, w, x, z) and l/I. The voice
  is Windows' built-in one (`say` on macOS, `espeak` on Linux). Timing and odds are at the top of `learning.py`.

  **Scoring:** a wrong hit costs the balloon's points times p / (1 − p), where p is the share of balloons on
  screen with the answer: 1 point for a plain balloon when half are right, less when fewer are. So hitting at
  random comes out even (in a simulated 20-minute game of random throws, within ±0.15 points per hit, +0.01 on
  average over six runs). Scores stay whole numbers: each team's leftover fraction of a point carries over to
  its next wrong hit. The same balloon can't cost points twice within a second. A ball that lands between
  balloons hits the nearest one. Combos don't multiply points in this mode, and penalty balloons are off,
  since the wrong numbers and letters play that part.
- **Answer** (`Show`, `Hide`; or `--learn-hidden`): with `Show`, the answer is also written at the top of the
  screen. With `Hide`, that box shows a loudspeaker instead, so players go by the voice alone.
- **Super pop** (`Off`, `On`; or `--superpop`): a smiling star floats across the screen every 15-25 seconds.
  Hitting it gives 10 seconds of Super pop (orange border, timer at the bottom): every hit also pops all
  balloons within about 330 px of it, with an expanding ring. With the Halloween theme, the star out of a "?"
  box gives Super pop too. With Learn on, Super pop pops only the balloons with the answer.

The choices stay the same after "Play Again".

## Ground

The playing field starts 18% up from the bottom of the screen (`GROUND_FRACTION` in `game.py`). Below that is
Mario-style ground, with a grass edge over brick-pattern dirt. Balloons rise out from behind it and can't be hit
until their middle has cleared the grass. With the Halloween theme, the pipes stand on the ground and the spiky
shell walks along it. The ground is drawn in orange-brown and green, away from the ball detectors' yellow.

Every registered hit (camera or mouse) leaves a faint purple ring where it landed, fading over about ¾ of a
second, so you can see where the camera thought the ball hit, even on a miss.

## Power-ups

The game features several power-ups that appear during gameplay:

- **Slow Motion**: Slows down all balloons
- **Double Points**: Doubles the score for each popped balloon
- **Balloon Magnet**: Attracts balloons to the center of the screen
- **Multi-Ball**: Allows hitting multiple balloons with one throw
- **Giant Ball**: Increases the effective size of your ball
- **Freeze**: Temporarily freezes all balloons
- **Chain Reaction**: Creates a chain reaction of pops when a balloon is hit

## Controls

- Physical balls are the main control method
- **ESC**: Leave fullscreen; in a window, pause/resume during play and quit from menus and results (close the window to quit mid-game; `q` in the camera window stops ball detection but leaves the game running)
- **F11**: Toggle fullscreen
- **P**: Pause/unpause game
- Mouse can be used to navigate menus and manually pop balloons

## Project Structure

- `main.py` - Main entry point that initializes the camera and game
- `game.py` - Core game logic, rendering and game states
- `CalibrationWizard.py` - Calibration tool for camera and projector
- `Kalman_filter.py` - Ball trajectory prediction
- `enhanced_effects.py` - Visual effects system
- `game_analytics.py` - Player statistics and achievements
- `config-system.py` - Configuration management
- `menu_system.py` - UI menu system
- `video_recorder.py` - Utility for recording gameplay

## Configuration Files

The game uses YAML files for configuration:

- `calibration.yaml` - Color calibration for ball detection
- `ball_calibration.yaml` - Ball size calibration
- `projector_calibration.yaml` - Projector boundaries
- `game_config.yaml` - Game settings (optional)

## Troubleshooting

### Camera not detected
- Ensure your camera is properly connected
- Try a different USB port
- Run `python CalibrationWizard.py` to test the camera
- With more than one camera, pick one by index: `python main.py --camera 1` (or `python CalibrationWizard.py --camera 1`, or set `BALLOON_CAMERA=1`). The default is 0. Recalibrate after switching cameras.

### Playing with a beach ball

`python main.py --ball beach` (or `BALLOON_BALL=beach`) replaces the blue/yellow colour trackers with `beach_ball.py`, which detects the moment a pale or banded ball (e.g. a white/yellow beach ball) hits the wall: the ball and its shadow on the projection meet only at the wall. Only the projector calibration is needed, not the colour or ball-size calibration. All balls count as one player. It was tuned on one room and one camera position, so expect to adjust the constants at the top of `beach_ball.py`.

By default (`--beach-mode loose`) a ball pressed onto the wall or landing right next to someone counts, at the cost of some pops while the ball is carried near the wall. `--beach-mode strict` ignores a ball joined to a person, which suits players throwing from a line a metre or two from the wall.

Both modes find a hit when the ball meets its own shadow, so they need the projector's light to reach the wall at an angle. If the projector shines almost straight at the wall, the ball hides its shadow and hits are missed; use `--beach-mode bounce` (`bounce_ball.py`) instead. It finds the moment a fast-moving yellow ball turns or stops at the wall, and it ignores duller yellows such as hair and khaki clothes. It errs on the side of popping, so pushing the ball onto the wall counts too.

A hit that misses but lands near a balloon pushes the balloon away (no points).

Play with the room lights off. The detector relies on the ball's shadow on the projection being much darker than the wall; with the lights on, shadows wash out and lit clothing or hair near the wall can be mistaken for the ball and its shadow.

### Playing with punch balloons

`--beach-mode bounce4` (with `--ball beach`) is for punch balloons on rubber bands, one each in red, green, blue and
yellow: `python main.py --camera 0 --ball beach --beach-mode bounce4 --learn numbers`. The detector finds the
moment a vivid red, green, blue or yellow blob turns or stops at the wall and reports its colour; each colour has
its own cooldown, so several players can punch at once. A punch balloon held on its band counts, since that is how
they are played. The projected ("pop") balloons are pale with one colour each (outline and badge), so they can't pass
for a punch balloon. Any punch pops any pop balloon; a punch of the same colour scores 3x with a flash in that colour,
and with Learn on, the same colour and the called number or letter scores 15x with a whole-screen celebration.
Balloons appear on the grass line, rise into the lower part of the screen (which players can reach), drift there
for 10 seconds and then float away. A miss leaves balloons where they are. Thresholds were measured on Dec 14, 2026
with camera 0 about 5 m from the wall; they are at the top of `bounce_ball.py`. Each camera hit is logged in
`game.log` as popped, or missed with the distance to the nearest balloon.

### Poor ball detection
- Adjust lighting conditions
- Recalibrate the color detection system
- Use balls with more vibrant colors

### Performance issues
- Lower the camera resolution in `config-system.py`
- Enable frame skipping in settings
- Close other resource-intensive applications

## Development

To modify the game or contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- OpenCV for computer vision capabilities
- PyGame for game rendering
- All contributors and testers
