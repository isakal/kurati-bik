"""Command line interface: `exodia` (or its alias `kurati-bik`)."""

from __future__ import annotations

from pathlib import Path

import typer

from . import __version__

app = typer.Typer(
    help="Turn a photo of a friend into five trading cards: head, two arms and two legs.",
    no_args_is_help=True,
    add_completion=False,
)


def _version(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", callback=_version, is_eager=True, help="Show the version and exit."
    ),
) -> None:
    pass


@app.command()
def make(
    photo: Path = typer.Argument(
        ..., exists=True, dir_okay=False, readable=True, help="Photo of one person, full body."
    ),
    out: Path = typer.Option(Path("cards"), "--out", "-o", help="Folder to write into."),
    name: str | None = typer.Option(
        None, "--name", "-n", help="Friend's name on the cards (default: the photo's file name)."
    ),
    mirror: bool = typer.Option(
        False,
        "--mirror",
        help="Use the picture's left and right instead of your friend's own left and right.",
    ),
    debug: bool = typer.Option(
        False,
        "--debug",
        help="Also save the joint overlay, person mask, part map and raw cut-outs.",
    ),
) -> None:
    """Make the five cards from PHOTO."""
    from .debug import draw_debug, draw_parts, mask_image
    from .parts import PART_NAMES, cut_parts, part_map
    from .pose import PoseError, detect_pose, load_image
    from .render import render_card
    from .texts import card_text

    image = load_image(photo)
    try:
        pose = detect_pose(image)
    except PoseError as err:
        typer.secho(str(err), fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from err

    out.mkdir(parents=True, exist_ok=True)
    if debug:
        draw_debug(image, pose).save(out / "debug_pose.png")
        mask_image(pose).save(out / "debug_mask.png")
        draw_parts(image, part_map(pose)).save(out / "debug_parts.png")
        typer.echo(f"Wrote debug_pose.png, debug_mask.png and debug_parts.png to {out}")

    cutouts, problems = cut_parts(image, pose, mirror=mirror)
    friend = name or _name_from_file(photo)
    written = 0
    for number, part in enumerate(PART_NAMES, start=1):
        if part not in cutouts:
            typer.secho(f"Skipped {part}: {problems[part]}", fg=typer.colors.YELLOW, err=True)
            continue
        if debug:
            cutout_dir = out / "cutouts"
            cutout_dir.mkdir(exist_ok=True)
            cutouts[part].image.save(cutout_dir / f"{part}.png")
        card = render_card(cutouts[part].image, card_text(part, friend), number)
        card.save(out / f"{part}.png")
        written += 1
    typer.echo(f"Wrote {written} of 5 cards for {friend} to {out}")
    if not written:
        raise typer.Exit(1)


def _name_from_file(photo: Path) -> str:
    """'marko_beach-2024.jpg' -> 'Marko Beach 2024'."""
    words = photo.stem.replace("_", " ").replace("-", " ").split()
    return " ".join(w[:1].upper() + w[1:] for w in words) or "Friend"
