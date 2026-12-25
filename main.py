#!/usr/bin/env python3
"""Minimal MP3 player — entry point."""

import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

from player import AudioPlayer
from playlist import PlaylistLibrary
from ui import PlayerHUD



def main() -> None:
    library = PlaylistLibrary()
    player = AudioPlayer()
    app = PlayerHUD(library, player)
    app.mainloop()


if __name__ == "__main__":
    main()
