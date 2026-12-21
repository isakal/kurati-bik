# kurati-bik

**Turn a photo of a friend into a set of five trading cards: their head, both arms and both legs.**

Give it one full-body photo. It finds the person, cuts them into five pieces and puts each piece on its own card with a name, a level, a bit of card text and ATK/DEF. Put all five on the table and the set is complete.

| You give it this | It finds the body | You get this |
| :---: | :---: | :---: |
| <img src="docs/images/example-photo.jpg" width="240" alt="Full-body photo of a person in a shiny tracksuit"> | <img src="docs/images/example-pose.jpg" width="240" alt="The same photo with the detected skeleton drawn on top"> | <img src="docs/images/example-head.jpg" width="240" alt="The finished head card"> |

And with `--sheet`, all five cards laid out as the whole figure:

<p align="center">
  <img src="docs/images/example-sheet.jpg" width="720" alt="All five cards: arms on either side of the head, legs below">
</p>

It works on action shots too, as long as the arms and legs can be seen:

| Photo | Cards |
| :---: | :---: |
| <img src="docs/images/action-photo.jpg" width="240" alt="Table tennis player mid-shot"> | <img src="docs/images/action-sheet.jpg" width="420" alt="The five cards made from the table tennis photo"> |

---

## Contents

- [kurati-bik](#kurati-bik)
  - [Contents](#contents)
  - [Quick start](#quick-start)
  - [Install](#install)
    - [1. Install uv](#1-install-uv)
    - [2. Install kurati-bik](#2-install-kurati-bik)
    - [Updating and removing](#updating-and-removing)
  - [Make your first cards](#make-your-first-cards)
  - [Taking a good photo](#taking-a-good-photo)
  - [All the options](#all-the-options)
    - [Environment variables](#environment-variables)
  - [Troubleshooting](#troubleshooting)
  - [Working on the code](#working-on-the-code)
  - [Credits and licence](#credits-and-licence)
    - [Card frames](#card-frames)
    - [Fonts](#fonts)
    - [Example images](#example-images)

---

## Quick start

If you already have [uv](https://docs.astral.sh/uv/) and access to this repo:

```sh
uv tool install git+ssh://git@github.com/isakal/kurati-bik.git

exodia make friend.jpg --name Ivan
```

That's it: five PNG cards in a `cards/` folder.

## Install

### 1. Install uv

kurati-bik is a Python tool, and [uv](https://docs.astral.sh/uv/) takes care of Python and every dependency for you. You don't need to install Python yourself.

```sh
# macOS (with Homebrew)
brew install uv

# macOS / Linux (without Homebrew)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Check it worked with `uv --version`.

### 2. Install kurati-bik

The repo is private, so you need a GitHub account that has access to it, with an [SSH key set up](https://docs.github.com/en/authentication/connecting-to-github-with-ssh).

```sh
uv tool install git+ssh://git@github.com/isakal/kurati-bik.git
```

This gives you the `exodia` command (`kurati-bik` works too). Check it with:

```sh
exodia --version
```

If your shell says `command not found`, run `uv tool update-shell`, then open a new terminal.

### Updating and removing

```sh
uv tool upgrade kurati-bik      # get the latest version
uv tool uninstall kurati-bik    # remove it again
```

## Make your first cards

```sh
exodia make friend.jpg --name Ivan
```

The first run downloads the pose model (about 9 MB) into `~/.cache/kurati-bik/`, so it takes a few seconds longer. After that it works offline.

You get five cards in `cards/`, each 813 × 1185 px:

| File | Card | Frame |
| --- | --- | --- |
| `head.png` | Head of Ivan | Orange Effect frame, level 3 |
| `left_arm.png` | Left Arm of Ivan | Yellow Normal frame, level 1 |
| `right_arm.png` | Right Arm of Ivan | Yellow Normal frame, level 1 |
| `left_leg.png` | Left Leg of Ivan | Yellow Normal frame, level 1 |
| `right_leg.png` | Right Leg of Ivan | Yellow Normal frame, level 1 |

Arms and legs are turned so they hang straight down, and the head is levelled.

"Left" and "right" are your friend's own sides. In a photo where they face the camera, their left arm is on the right of the picture. Add `--mirror` if you'd rather go by the picture.

A few more things to try:

```sh
# All five cards laid out as one picture, with gold foil names
exodia make friend.jpg --name Ivan --sheet --foil gold

# Only the head, as a JPG, with a comic-book look
exodia make friend.jpg --parts head --style comic --format jpg

# Put the cards somewhere else
exodia make friend.jpg --out ~/Desktop/ivan-cards
```

## Taking a good photo

The cut-out is only as good as the photo. For the best cards:

- **Get the whole body in**, head to feet, with a bit of space around it.
- **One person only.** With several people in the shot it may pick the wrong one.
- **Arms and legs apart** from the body. A star jump or a wide stance works great. Folded arms or hands in pockets don't.
- **Good light** and a background that doesn't match their clothes.
- **Phone photos are fine**, including iPhone HEIC files. JPEG and PNG work too.

If a part is hidden or out of frame, that card is skipped and you get a tip for a better photo. The other cards are still made.

## All the options

```
exodia make PHOTO [OPTIONS]
```

| Option | What it does | Default |
| --- | --- | --- |
| `--name`, `-n` | Friend's name on the cards | The photo's file name (`ivan_b.jpg` gives "Ivan B") |
| `--out`, `-o` | Folder to write the cards into | `cards/` |
| `--parts`, `-p` | Only make some cards, e.g. `--parts head,left_arm` | All five |
| `--style` | Photo filter for the art: `none`, `duotone` or `comic` | `none` |
| `--foil` | Shiny card names: `none`, `gold` or `rainbow` | `none` |
| `--sheet` | Also save `sheet.png` with all the cards laid out as the figure | Off |
| `--format`, `-f` | `png` or `jpg` | `png` |
| `--mirror` | Use the picture's left and right instead of your friend's own | Off |
| `--debug` | Also save what it saw: skeleton, cut-out mask, body-part map and raw cut-outs | Off |

Run `exodia make --help` to see the same list in your terminal.

### Environment variables

| Variable | What it does |
| --- | --- |
| `KURATI_BIK_CACHE` | Where the pose model is stored (default `~/.cache/kurati-bik/`) |
| `KURATI_BIK_FONTS` | A folder of card fonts to use instead of the bundled ones (see [Fonts](#fonts)) |

## Troubleshooting

**`exodia: command not found`**
Run `uv tool update-shell` and open a new terminal.

**`Permission denied (publickey)` while installing**
Your GitHub SSH key isn't set up, or your account has no access to the repo. See [GitHub's SSH guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh).

**A card is missing**
That body part couldn't be seen clearly. Read the tip it printed and try another photo (see [Taking a good photo](#taking-a-good-photo)).

**A cut looks wrong** (bits of background, a missing hand)
Run it again with `--debug` and look at `debug_pose.png` and `debug_parts.png` in the output folder. They show where it thinks each joint and body part is:

<p align="center">
  <img src="docs/images/example-pose.jpg" width="300" alt="Detected skeleton">
  <img src="docs/images/example-parts.jpg" width="300" alt="Body parts, each in its own colour">
</p>

If the skeleton is off, a clearer photo usually fixes it.

**Left and right are swapped**
Add `--mirror`.

**The first run seems stuck**
It's downloading the pose model. This needs an internet connection once.

## Working on the code

```sh
git clone git@github.com:isakal/kurati-bik.git
cd kurati-bik
uv sync                         # installs everything into .venv
uv run exodia make friend.jpg   # run your local copy
```

Tests:

```sh
uv run pytest                                       # fast tests, no model needed
KURATI_BIK_SAMPLE=photo.jpg uv run pytest -m slow   # also run the real pose model on a photo
```

Where things live:

| Path | What's in it |
| --- | --- |
| `src/kurati_bik/cli.py` | The `exodia` command and its options |
| `src/kurati_bik/pose.py`, `landmarks.py`, `models.py` | Finding the person and their joints |
| `src/kurati_bik/parts.py` | Cutting out the five body parts |
| `src/kurati_bik/render.py`, `fonts.py`, `styles.py` | Drawing the finished card |
| `src/kurati_bik/texts.py` | Card names, type lines, card text and ATK/DEF. Edit this to write your own |
| `src/kurati_bik/debug.py` | The `--debug` pictures |
| `src/kurati_bik/assets/` | Card frames, icons and fonts |

## Credits and licence

### Card frames

The frames and level star come from the *Ultimate High-Quality Yu-Gi-Oh! Series 10 Card Template* by [Alixsep](https://www.deviantart.com/alixsep), used with the author's personal permission for this private project. The DARK attribute icon was supplied by the project owner. See `src/kurati_bik/assets/frames/README.md`.

**Keep this repository private.** These files may not be redistributed.

All card text and the art background are our own.

### Fonts

By default the cards use [Cinzel](https://fonts.google.com/specimen/Cinzel) and [EB Garamond](https://fonts.google.com/specimen/EB+Garamond). Both are bundled and licensed under the SIL Open Font License (see `src/kurati_bik/assets/fonts/`).

If you have the template's own fonts (Matrix, Stone Serif, Palatino), install them or point `KURATI_BIK_FONTS` at their folder, and the cards will use them automatically. They're commercial fonts, so they aren't in this repo.

### Example images

The pictures in `docs/images/` were made by running `exodia make --sheet --debug` on the two example photos: `example-*` from the tracksuit photo and `action-*` from the table tennis photo.
