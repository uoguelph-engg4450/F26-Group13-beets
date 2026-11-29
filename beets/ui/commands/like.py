"""The `like` and `unlike` commands: mark tracks as favourites."""

from __future__ import annotations

from typing import TYPE_CHECKING

from beets import ui
from beets.exceptions import UserError

if TYPE_CHECKING:
    from beets.library import Library


def set_liked(lib: Library, query: list[str], liked: bool) -> None:
    """Set the ``liked`` flag on every track matching `query`."""
    verb = "Liked" if liked else "Unliked"
    # An empty query matches the whole library, which is never what a single
    # "like" means; `beet unlike liked:true` clears every like on purpose.
    if not query:
        raise UserError(f"{verb[:-1]} which tracks? Give a query.")

    items = lib.items(query)
    if not items:
        raise UserError("No matching tracks found.")

    changed = 0
    with lib.transaction():
        for item in items:
            if item.liked == liked:
                continue
            item.liked = liked
            item.store(["liked"])
            ui.print_(format(item))
            changed += 1

    unchanged = len(items) - changed
    summary = f"{verb} {changed} track{'' if changed == 1 else 's'}."
    if unchanged:
        summary += f" {unchanged} already {verb.lower()}."
    ui.print_(summary)


like_cmd = ui.Subcommand("like", help="mark tracks as liked (favourites)")
like_cmd.func = lambda lib, _opts, args: set_liked(lib, args, True)

unlike_cmd = ui.Subcommand("unlike", help="remove the liked mark from tracks")
unlike_cmd.func = lambda lib, _opts, args: set_liked(lib, args, False)

__all__ = ["like_cmd", "unlike_cmd"]
