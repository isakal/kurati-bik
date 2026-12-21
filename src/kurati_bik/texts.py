"""Default words printed on each card. All of it is our own text."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CardText:
    title: str
    frame: str  # "effect" or "normal"
    level: int
    type_line: str
    body: str
    atk: int
    defence: int


_DEFAULTS: dict[str, tuple[str, str, int, str, str, int, int]] = {
    "head": (
        "Head of {name}",
        "effect",
        3,
        "Friend / Effect",
        "The mind behind every plan, and the reason every plan runs late. "
        "Gather all five pieces of {name} on the table and the whole friend group "
        "has to do what you say, for one evening.",
        1500,
        1200,
    ),
    "left_arm": (
        "Left Arm of {name}",
        "normal",
        1,
        "Friend",
        "The left arm of {name}, sealed away after one too many group photos. "
        "It still waves when someone says their name.",
        300,
        250,
    ),
    "right_arm": (
        "Right Arm of {name}",
        "normal",
        1,
        "Friend",
        "The right arm of {name}. It has carried every round of drinks "
        "and holds the power to send a message at 3 AM.",
        300,
        250,
    ),
    "left_leg": (
        "Left Leg of {name}",
        "normal",
        1,
        "Friend",
        "The left leg of {name}. It never skipped leg day, "
        "but it did skip a few lectures.",
        300,
        250,
    ),
    "right_leg": (
        "Right Leg of {name}",
        "normal",
        1,
        "Friend",
        "The right leg of {name}. It always finds its way back home, "
        "even when {name} doesn't.",
        300,
        250,
    ),
}


def card_text(part: str, name: str) -> CardText:
    title, frame, level, type_line, body, atk, defence = _DEFAULTS[part]
    return CardText(
        title=title.format(name=name),
        frame=frame,
        level=level,
        type_line=type_line,
        body=body.format(name=name),
        atk=atk,
        defence=defence,
    )
