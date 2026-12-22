from __future__ import annotations

import argparse
from typing import Sequence, TypeVar

Item = TypeVar("Item")


def share_of(items: Sequence[Item], part: int, parts: int) -> Sequence[Item]:
    return items[part - 1::parts]


def chosen_part(text: str) -> tuple[int, int]:
    part, parts = (int(number) for number in text.split("/"))
    if not 1 <= part <= parts:
        raise ValueError(text)
    return part, parts


def part_from_command_line(description: str, judged: str) -> tuple[int, int]:
    options = argparse.ArgumentParser(description=description)
    options.add_argument("--part", type=chosen_part, default=(1, 1), metavar="K/N",
                         help=f"judge every N-th {judged}, starting at the K-th; the last part also judges what they share")
    return options.parse_args().part
