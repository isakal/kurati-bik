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
uv run exodia make friend.jpg --debug --out cards/
```

`--debug` writes `debug_pose.png` (joints and skeleton over the photo, one colour per body part) and `debug_mask.png` (the person cut-out mask).

Card rendering comes in milestones 2 and 3.

## Develop

```sh
uv run pytest                 # fast tests, no model needed
KURATI_BIK_SAMPLE=photo.jpg uv run pytest -m slow   # also run the real pose model
```

## Card frames

See `src/kurati_bik/assets/frames/README.md`. The frames are used with the author's permission. Keep this repository private.
