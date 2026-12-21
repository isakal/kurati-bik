# kurati-bik

Turn a photo of a friend into five trading cards: head, left arm, right arm, left leg and right leg.

"Left" and "right" are your friend's own sides, so in a photo facing the camera their left arm is on the right of the picture.

## Install

Needs Python 3.12 or newer and [uv](https://docs.astral.sh/uv/) (`brew install uv` on a Mac).

To use it as a command anywhere on your machine:

```sh
uv tool install git+ssh://git@github.com/isakal/kurati-bik.git
exodia make friend.jpg --name Marko
```

To work on the code instead, clone the repo and run `uv sync`, then use `uv run exodia ...`.

The first run downloads the pose model (about 9 MB) into `~/.cache/kurati-bik/`. Set `KURATI_BIK_CACHE` to use another folder. iPhone HEIC photos work as well as JPEG and PNG.

## Use

The command is `exodia`, with `kurati-bik` as an alias.

```sh
uv run exodia make marko.jpg --name Marko --out cards/
```

This writes five cards to `cards/`: `head.png`, `left_arm.png`, `right_arm.png`, `left_leg.png` and `right_leg.png` (813 x 1185 px). The head uses the orange Effect frame and the limbs the yellow Normal frame. Arms and legs are turned to hang straight down and the head is levelled. A part that is out of frame or hidden is skipped with a message.

| Option | What it does |
| --- | --- |
| `--name`, `-n` | Friend's name on the cards (default: the photo's file name, so `marko_b.jpg` gives "Marko B") |
| `--out`, `-o` | Folder to write into (default `cards/`) |
| `--parts`, `-p` | Only some cards, for example `--parts head,left_arm` |
| `--style` | Photo filter for the art: `none` (default), `duotone` or `comic` |
| `--foil` | Shiny card names: `none` (default), `gold` or `rainbow` |
| `--sheet` | Also write `sheet.png`: all the cards laid out as the whole figure (arms beside the head, legs below) |
| `--format`, `-f` | `png` (default) or `jpg` |
| `--mirror` | Use the picture's left and right instead of your friend's own |
| `--debug` | Also write `debug_pose.png` (skeleton), `debug_mask.png` (cut-out mask), `debug_parts.png` (each body part in its own colour) and the raw cut-outs in `cutouts/` |

If a part can't be seen, that card is skipped with a message and a tip for a better photo. The command exits with an error only when no card could be made.

Card names, type lines and text are in `src/kurati_bik/texts.py`.

## Develop

```sh
uv run pytest                 # fast tests, no model needed
KURATI_BIK_SAMPLE=photo.jpg uv run pytest -m slow   # also run the real pose model
```

## Card frames

See `src/kurati_bik/assets/frames/README.md`. The frames are used with the author's permission. Keep this repository private.

The level star and DARK attribute icon also come from that template. All card text and the art background are our own.

### Fonts

The template's fonts (Matrix, Stone Serif, Palatino) are commercial, so they are not in this repo. If you install them from the template's `Fonts` folder (select all, double-click, Install), the cards use them automatically. You can also point `KURATI_BIK_FONTS` at that folder instead of installing them. Without them, the cards use the bundled open-licensed Cinzel and EB Garamond (see `src/kurati_bik/assets/fonts/`).
