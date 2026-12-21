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
    mirror: bool = typer.Option(
        False,
        "--mirror",
        help="Use the picture's left and right instead of your friend's own left and right.",
    ),
    debug: bool = typer.Option(
        False, "--debug", help="Also save the joint overlay, person mask and part map."
    ),
) -> None:
    """Make the five cards from PHOTO."""
    from .debug import draw_debug, draw_parts, mask_image
    from .parts import PART_NAMES, cut_parts, part_map
    from .pose import PoseError, detect_pose, load_image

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
    cutout_dir = out / "cutouts"
    cutout_dir.mkdir(exist_ok=True)
    for name in PART_NAMES:
        if name in cutouts:
            cutouts[name].image.save(cutout_dir / f"{name}.png")
        else:
            typer.secho(f"Skipped {name}: {problems[name]}", fg=typer.colors.YELLOW, err=True)
    typer.echo(f"Wrote {len(cutouts)} of 5 cut-outs to {cutout_dir}")
    if not cutouts:
        raise typer.Exit(1)
