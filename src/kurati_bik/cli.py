"""Command line interface: `exodia` (or its alias `kurati-bik`)."""

from __future__ import annotations

from enum import Enum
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


class Foil(str, Enum):
    none = "none"
    gold = "gold"
    rainbow = "rainbow"


class ImageFormat(str, Enum):
    png = "png"
    jpg = "jpg"


class Style(str, Enum):
    none = "none"
    duotone = "duotone"
    comic = "comic"


PART_HELP = "head, left_arm, right_arm, left_leg, right_leg"


def _parse_parts(value: str | None) -> list[str]:
    from .parts import PART_NAMES

    if not value:
        return list(PART_NAMES)
    parts = [p.strip().replace("-", "_") for p in value.split(",") if p.strip()]
    unknown = [p for p in parts if p not in PART_NAMES]
    if unknown:
        raise typer.BadParameter(f"unknown part {', '.join(unknown)}; pick from {PART_HELP}")
    return [p for p in PART_NAMES if p in parts]


@app.command()
def make(
    photo: Path = typer.Argument(
        ..., exists=True, dir_okay=False, readable=True, help="Photo of one person, full body."
    ),
    out: Path = typer.Option(Path("cards"), "--out", "-o", help="Folder to write into."),
    name: str | None = typer.Option(
        None, "--name", "-n", help="Friend's name on the cards (default: the photo's file name)."
    ),
    parts: str | None = typer.Option(
        None, "--parts", "-p", help=f"Only these parts, comma-separated: {PART_HELP}."
    ),
    style: Style = typer.Option(Style.none, "--style", help="Photo filter for the art."),
    foil: Foil = typer.Option(Foil.none, "--foil", help="Shiny foil on the card names."),
    sheet: bool = typer.Option(
        False, "--sheet", help="Also save sheet.png with all the cards laid out as the figure."
    ),
    image_format: ImageFormat = typer.Option(
        ImageFormat.png, "--format", "-f", help="File type of the cards."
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
    from .render import render_card, render_sheet
    from .styles import apply_style
    from .texts import card_text

    wanted = _parse_parts(parts)
    try:
        image = load_image(photo)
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
    cards = {}
    for part in wanted:
        if part not in cutouts:
            typer.secho(f"Skipped {part}: {problems[part]}", fg=typer.colors.YELLOW, err=True)
            continue
        if debug:
            cutout_dir = out / "cutouts"
            cutout_dir.mkdir(exist_ok=True)
            cutouts[part].image.save(cutout_dir / f"{part}.png")
        art = apply_style(cutouts[part].image, style.value)
        number = PART_NAMES.index(part) + 1
        card = render_card(art, card_text(part, friend), number, foil=foil.value)
        _save(card, out / part, image_format)
        cards[part] = card
    written = len(cards)
    if sheet and cards:
        _save(render_sheet(cards), out / "sheet", image_format)
        typer.echo(f"Wrote the sheet to {out / 'sheet'}.{image_format.value}")

    typer.echo(f"Wrote {written} of {len(wanted)} cards for {friend} to {out}")
    if written < len(wanted):
        typer.secho(
            "Tip: use a photo of one person, full body, facing the camera, "
            "with arms a little away from the body.",
            fg=typer.colors.YELLOW,
            err=True,
        )
    if not written:
        raise typer.Exit(1)


def _save(image, stem: Path, image_format: ImageFormat) -> None:
    path = stem.with_suffix(f".{image_format.value}")
    if image_format is ImageFormat.jpg:
        image.convert("RGB").save(path, quality=92)
    else:
        image.save(path)


def _name_from_file(photo: Path) -> str:
    """'marko_beach-2024.jpg' -> 'Marko Beach 2024'."""
    words = photo.stem.replace("_", " ").replace("-", " ").split()
    return " ".join(w[:1].upper() + w[1:] for w in words) or "Friend"
