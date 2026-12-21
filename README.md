# kurati-bik

Turn a photo of a friend into five trading cards: head, left arm, right arm, left leg and right leg.

"Left" and "right" are your friend's own sides, so in a photo facing the camera their left arm is on the right of the picture.

## Install

Needs Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
```

The first run downloads the pose model (about 9 MB) into `~/.cache/kurati-bik/`. Set `KURATI_BIK_CACHE` to use another folder.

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
| `--mirror` | Use the picture's left and right instead of your friend's own |
| `--debug` | Also write `debug_pose.png` (skeleton), `debug_mask.png` (cut-out mask), `debug_parts.png` (each body part in its own colour) and the raw cut-outs in `cutouts/` |

Card names, type lines and text are in `src/kurati_bik/texts.py`.

## Develop

```sh
uv run pytest                 # fast tests, no model needed
KURATI_BIK_SAMPLE=photo.jpg uv run pytest -m slow   # also run the real pose model
```

## Card frames

See `src/kurati_bik/assets/frames/README.md`. The frames are used with the author's permission. Keep this repository private.

Fonts are Cinzel and EB Garamond (SIL Open Font License), see `src/kurati_bik/assets/fonts/`. The level markers, attribute badge, art background and all card text are our own.
