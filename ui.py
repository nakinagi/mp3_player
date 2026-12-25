"""Minimalistic HUD for the MP3 player."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from typing import Callable

from player import AudioPlayer
from playlist import PlaylistLibrary, Track


# Muted charcoal palette — quiet, no chrome
BG = "#121212"
SURFACE = "#1a1a1a"
FG = "#e8e8e8"
MUTED = "#7a7a7a"
ACCENT = "#c4c4c4"
BORDER = "#2a2a2a"
SELECT = "#2e2e2e"
FONT = ("Adwaita Mono", 11)
FONT_SM = ("Adwaita Mono", 10)
FONT_LG = ("Adwaita Mono", 14)


class PlayerHUD(tk.Tk):
    def __init__(self, library: PlaylistLibrary, player: AudioPlayer) -> None:
        super().__init__()
        self.library = library
        self.player = player

        self.title("mp3")
        self.configure(bg=BG)
        self.geometry("420x520")
        self.minsize(360, 440)
        self.resizable(True, True)

        self._build()
        self._bind_keys()
        self._poll_end()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # --- layout ---------------------------------------------------------

    def _build(self) -> None:
        root = tk.Frame(self, bg=BG, padx=20, pady=20)
        root.pack(fill=tk.BOTH, expand=True)

        # Now playing
        self.now_playing = tk.Label(
            root,
            text="—",
            bg=BG,
            fg=FG,
            font=FONT_LG,
            anchor="w",
            wraplength=360,
        )
        self.now_playing.pack(fill=tk.X, pady=(0, 4))

        self.playlist_label = tk.Label(
            root,
            text=self.library.active_name,
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
            anchor="w",
        )
        self.playlist_label.pack(fill=tk.X, pady=(0, 16))

        # Track list
        list_frame = tk.Frame(root, bg=BORDER, padx=1, pady=1)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.track_list = tk.Listbox(
            list_frame,
            bg=SURFACE,
            fg=FG,
            selectbackground=SELECT,
            selectforeground=FG,
            activestyle="none",
            borderwidth=0,
            highlightthickness=0,
            font=FONT,
            exportselection=False,
        )
        self.track_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.track_list.bind("<Double-Button-1>", lambda _e: self.choose_song())
        self.track_list.bind("<<ListboxSelect>>", self._on_list_select)

        scroll = tk.Scrollbar(
            list_frame,
            orient=tk.VERTICAL,
            command=self.track_list.yview,
            bg=SURFACE,
            troughcolor=SURFACE,
            activebackground=MUTED,
            borderwidth=0,
            highlightthickness=0,
            width=8,
        )
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.track_list.config(yscrollcommand=scroll.set)

        # Transport
        controls = tk.Frame(root, bg=BG)
        controls.pack(fill=tk.X, pady=(16, 8))

        for text, cmd in (
            ("⟨⟨", self.go_back),
            ("▶ / ❚❚", self.toggle_play),
            ("⟩⟩", self.skip),
        ):
            self._btn(controls, text, cmd).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # Actions
        actions = tk.Frame(root, bg=BG)
        actions.pack(fill=tk.X, pady=(4, 0))

        for text, cmd in (
            ("+ file", self.add_file),
            ("choose", self.choose_song),
            ("playlist", self.create_playlist),
        ):
            self._btn(actions, text, cmd, muted=True).pack(
                side=tk.LEFT, expand=True, fill=tk.X, padx=2
            )

        # Volume
        volume = tk.Frame(root, bg=BG)
        volume.pack(fill=tk.X, pady=(12, 0))

        tk.Label(volume, text="vol", bg=BG, fg=MUTED, font=FONT_SM).pack(side=tk.LEFT)

        self.volume_label = tk.Label(
            volume,
            text=f"{int(self.player.volume * 100)}%",
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
            width=4,
            anchor="e",
        )
        self.volume_label.pack(side=tk.RIGHT)

        self.volume_var = tk.DoubleVar(value=self.player.volume * 100)
        self.volume_slider = tk.Scale(
            volume,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.volume_var,
            command=self._on_volume,
            showvalue=False,
            bg=BG,
            fg=ACCENT,
            troughcolor=SURFACE,
            activebackground=ACCENT,
            highlightthickness=0,
            borderwidth=0,
            sliderrelief=tk.FLAT,
            length=200,
        )
        self.volume_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8))

        # Playlist switcher
        switch = tk.Frame(root, bg=BG)
        switch.pack(fill=tk.X, pady=(12, 0))

        tk.Label(switch, text="list", bg=BG, fg=MUTED, font=FONT_SM).pack(side=tk.LEFT)

        self.playlist_var = tk.StringVar(value=self.library.active_name)
        self.playlist_menu = tk.OptionMenu(
            switch,
            self.playlist_var,
            *self.library.names,
            command=self._switch_playlist,
        )
        self.playlist_menu.configure(
            bg=SURFACE,
            fg=FG,
            activebackground=SELECT,
            activeforeground=FG,
            highlightthickness=0,
            borderwidth=0,
            font=FONT_SM,
            indicatoron=0,
            padx=8,
            pady=4,
        )
        self.playlist_menu["menu"].configure(
            bg=SURFACE,
            fg=FG,
            activebackground=SELECT,
            activeforeground=FG,
            font=FONT_SM,
            borderwidth=0,
        )
        self.playlist_menu.pack(side=tk.RIGHT)

        self._refresh_list()

    def _btn(
        self,
        parent: tk.Widget,
        text: str,
        command: Callable[[], None],
        muted: bool = False,
    ) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=SURFACE,
            fg=MUTED if muted else ACCENT,
            activebackground=SELECT,
            activeforeground=FG,
            relief=tk.FLAT,
            borderwidth=0,
            font=FONT_SM,
            cursor="hand2",
            padx=10,
            pady=8,
        )

    def _bind_keys(self) -> None:
        self.bind("<space>", lambda _e: self.toggle_play())
        self.bind("<Right>", lambda _e: self.skip())
        self.bind("<Left>", lambda _e: self.go_back())
        self.bind("<Up>", lambda _e: self.nudge_volume(5))
        self.bind("<Down>", lambda _e: self.nudge_volume(-5))
        self.bind("<Control-o>", lambda _e: self.add_file())
        self.bind("<Return>", lambda _e: self.choose_song())
        self.bind("<Control-n>", lambda _e: self.create_playlist())

    # --- actions --------------------------------------------------------

    def add_file(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Add MP3",
            filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")],
        )
        if not paths:
            return
        try:
            self.library.active.add_many(list(paths))
        except (FileNotFoundError, ValueError) as exc:
            messagebox.showerror("Add file", str(exc))
            return
        self._refresh_list()
        if self.player.current_path is None and self.library.active.current:
            self._play_current()

    def choose_song(self) -> None:
        selection = self.track_list.curselection()
        if not selection:
            messagebox.showinfo("Choose", "Select a song in the list first.")
            return
        try:
            self.library.active.select(selection[0])
        except IndexError as exc:
            messagebox.showerror("Choose", str(exc))
            return
        self._play_current()

    def skip(self) -> None:
        track = self.library.active.next()
        if track is None:
            return
        self._sync_selection()
        self._play_current()

    def go_back(self) -> None:
        track = self.library.active.previous()
        if track is None:
            return
        self._sync_selection()
        self._play_current()

    def create_playlist(self) -> None:
        name = simpledialog.askstring("Playlist", "Name for the new playlist:")
        if name is None:
            return
        try:
            self.library.create(name)
        except ValueError as exc:
            messagebox.showerror("Playlist", str(exc))
            return
        self._rebuild_playlist_menu()
        self.playlist_var.set(name)
        self.playlist_label.config(text=name)
        self._refresh_list()
        self._update_now_playing(None)

    def toggle_play(self) -> None:
        if self.player.current_path is None:
            if self.library.active.current:
                self._play_current()
            else:
                messagebox.showinfo("Play", "Add an MP3 first.")
            return
        self.player.toggle_pause()
        self._update_now_playing(self.library.active.current)

    def nudge_volume(self, delta_percent: float) -> None:
        level = self.player.adjust_volume(delta_percent / 100.0)
        self.volume_var.set(level * 100)
        self.volume_label.config(text=f"{int(round(level * 100))}%")

    def _on_volume(self, value: str) -> None:
        level = float(value) / 100.0
        self.player.set_volume(level)
        self.volume_label.config(text=f"{int(round(level * 100))}%")

    def _switch_playlist(self, name: str) -> None:
        self.library.switch(name)
        self.playlist_label.config(text=name)
        self.player.stop()
        self._refresh_list()
        self._update_now_playing(None)

    # --- helpers --------------------------------------------------------

    def _play_current(self) -> None:
        track = self.library.active.current
        if track is None:
            return
        try:
            self.player.play(track.path)
        except Exception as exc:
            messagebox.showerror("Playback", f"Could not play file:\n{exc}")
            return
        self._sync_selection()
        self._update_now_playing(track)

    def _update_now_playing(self, track: Track | None) -> None:
        if track is None:
            self.now_playing.config(text="—")
            return
        suffix = "  ❚❚" if self.player.is_paused else ""
        self.now_playing.config(text=f"{track.name}{suffix}")

    def _refresh_list(self) -> None:
        self.track_list.delete(0, tk.END)
        for track in self.library.active:
            self.track_list.insert(tk.END, track.display)
        self._sync_selection()

    def _sync_selection(self) -> None:
        idx = self.library.active.current_index
        self.track_list.selection_clear(0, tk.END)
        if 0 <= idx < len(self.library.active):
            self.track_list.selection_set(idx)
            self.track_list.activate(idx)
            self.track_list.see(idx)

    def _on_list_select(self, _event: tk.Event) -> None:
        # Selection alone does not play — use choose / double-click / Enter.
        pass

    def _rebuild_playlist_menu(self) -> None:
        menu = self.playlist_menu["menu"]
        menu.delete(0, tk.END)
        for name in self.library.names:
            menu.add_command(
                label=name,
                command=lambda n=name: (self.playlist_var.set(n), self._switch_playlist(n)),
            )

    def _poll_end(self) -> None:
        if self.player.has_ended() and len(self.library.active) > 0:
            self.skip()
        self.after(400, self._poll_end)

    def _on_close(self) -> None:
        self.player.shutdown()
        self.destroy()
