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
    debug: bool = typer.Option(
        False, "--debug", help="Save the joint overlay and person mask next to the cards."
    ),
) -> None:
    """Make the five cards from PHOTO."""
    from .debug import draw_debug, mask_image
    from .pose import PoseError, detect_pose, load_image

    image = load_image(photo)
    try:
        pose = detect_pose(image)
    except PoseError as err:
        typer.secho(str(err), fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from err

    out.mkdir(parents=True, exist_ok=True)
    if debug:
        overlay_path = out / "debug_pose.png"
        mask_path = out / "debug_mask.png"
        draw_debug(image, pose).save(overlay_path)
        mask_image(pose).save(mask_path)
        typer.echo(f"Wrote {overlay_path} and {mask_path}")
    else:
        typer.echo("Card rendering arrives in a later milestone. Run with --debug for now.")
