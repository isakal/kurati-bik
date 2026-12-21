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
uv run exodia make friend.jpg --out cards/
```

This writes five transparent PNGs to `cards/cutouts/`: `head.png`, `left_arm.png`, `right_arm.png`, `left_leg.png` and `right_leg.png`. Arms and legs are turned to hang straight down, and the head is levelled. A part that is out of frame or hidden is skipped with a message.

| Option | What it does |
| --- | --- |
| `--out`, `-o` | Folder to write into (default `cards/`) |
| `--mirror` | Use the picture's left and right instead of your friend's own |
| `--debug` | Also write `debug_pose.png` (skeleton), `debug_mask.png` (cut-out mask) and `debug_parts.png` (each body part in its own colour) |

Card frames come in milestone 3.

## Develop

```sh
uv run pytest                 # fast tests, no model needed
KURATI_BIK_SAMPLE=photo.jpg uv run pytest -m slow   # also run the real pose model
```

## Card frames

See `src/kurati_bik/assets/frames/README.md`. The frames are used with the author's permission. Keep this repository private.
