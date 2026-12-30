# Neon Rabbit · Neon Car City

[Play Neon Rabbit in your browser](https://cynbabe568.github.io/Neon-Rabbit/)

Guide a mechanical rabbit across 11 rooftops in Neon Car City. Collect crystals, open all four chests, and land at the glowing finish gate on the last rooftop.

The game starts in Chinese. Select **English** in the top bar to switch languages at any time without interrupting your run. Your browser remembers your language and highest score across wins and losses when local storage is available. Reloading starts a new game without restoring progress.

## How to play

**Level 1 gives you one heart.** Hitting a bot from the side or falling into a pit ends your run immediately. Land on a bot from above to defeat it and bounce safely. Restart to try again from the first rooftop.

| Action | Keyboard | Touch |
| --- | --- | --- |
| Move | Left and right arrows or A and D | Hold the left or right button |
| Jump | Space, W, or Up arrow | Tap Jump |
| Double jump | Press a jump key again in midair | Tap Jump again in midair |
| Pause or resume | P or Esc | Tap Pause or Resume |
| Restart | R | Tap Restart |

On a phone, play upright or sideways. Regular browsers follow device orientation. Instagram and other detected in-app browsers start in landscape even when the window is locked upright. Turn the phone counterclockwise to play, or tap **Portrait** or **Landscape** to switch views without restarting. A device rotation or reload restores automatic selection. Hold a direction while tapping Jump. For wide gaps, take off near the edge and jump again near the top of your first jump.

## Scoring

| Action | Points |
| --- | ---: |
| Collect a crystal | 10 |
| Stomp a bot | 50 |
| Open a chest | 100 |
| Finish the level | 100 |

## Run locally

Download and extract the repository ZIP. Keep the files together and open `index.html` in a modern browser to play offline. No build step is required.

To serve the game locally, run this command from the repository root and open [localhost:3000](http://localhost:3000/).

```sh
python3 -m http.server 3000 --bind 127.0.0.1
```

## Run the tests

The browser tests require Python 3, Playwright for Python, and Chromium at `/usr/bin/chromium`. If Chromium is installed elsewhere, update `executable_path` in `test.py`. Run these commands from the repository root in a Python virtual environment.

```sh
python3 -m pip install playwright
python3 test.py
```

The test suite starts its own local server and checks desktop and simulated touch controls, rapid jumps, viewport stability, mid-run rotation, language switching, single-heart failures, safe stomps, four-chest finishes, and asset loading errors.
