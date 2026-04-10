"""Reusable Midnight Commander-style TUI components.

Classes
-------
FileBrowser
    Full-screen file picker. Navigate with ↑↓, confirm with Enter, cancel with Esc.
TextInputPrompt
    Full-screen text input dialog. Type freely, confirm with Enter, cancel with Esc.

Both share ``_BaseTUIPanel`` which renders the double-line border, title bar and
footer hints so that visual style is consistent and easy to extend.
"""

import curses
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Callable, Generic, TypeVar

T = TypeVar("T")

# ── Box-drawing chars (double line) ─────────────────────────────────────────
_TL = "┌"
_TR = "┐"
_BL = "└"
_BR = "┘"
_H  = "─"
_V  = "│"
_ML = "├"
_MR = "┤"


class _BaseTUIPanel(ABC, Generic[T]):
    """Abstract base for full-screen TUI panels with MC-style chrome.

    Subclasses implement ``_main(stdscr)`` and call ``_draw_chrome`` to render
    the outer frame, title bar and footer hints.
    """

    def __init__(self, title: str) -> None:
        self._title = title

    # ── Public API ────────────────────────────────────────────────────────

    def run(self) -> T | None:
        """Launch the panel inside a curses session and return the result."""
        return curses.wrapper(self._main)  # type: ignore[arg-type]

    # ── Chrome helpers ────────────────────────────────────────────────────

    def _draw_chrome(
        self,
        stdscr: "curses.window",
        footer_hints: list[str],
        *,
        extra_header_lines: int = 0,
    ) -> tuple[int, int, int, int]:
        """Draw border, title bar and footer; return content-area boundaries.

        Returns
        -------
        (top, bottom, left, right)
            Row/column indices of the first and last rows/columns that belong
            to the scrollable content area (inclusive on both ends).
        """
        h, w = stdscr.getmaxyx()
        stdscr.erase()

        # ── Outer border ──────────────────────────────────────────────────
        # Top edge
        stdscr.addstr(0, 0, _TL + _H * (w - 2) + _TR)
        # Bottom edge (safe: avoid addstr at col w-1 on last row → use addch)
        stdscr.addstr(h - 1, 0, _BL + _H * (w - 2))
        try:
            stdscr.addch(h - 1, w - 1, _BR)
        except curses.error:
            pass
        # Side edges
        for row in range(1, h - 1):
            stdscr.addch(row, 0, _V)
            stdscr.addch(row, w - 1, _V)

        # ── Title bar (row 1) ─────────────────────────────────────────────
        title_text = f" 📕 {self._title}   "
        stdscr.addstr(0, round((w / 2) - len(title_text) / 2), title_text[: w - 2], curses.A_BOLD)

        # ── Optional extra header rows (e.g. directory path) ─────────────
        content_top = 3
        for _ in range(extra_header_lines):
            content_top += 1
        if extra_header_lines:
            # Separator after extra header
            stdscr.addstr(content_top, 0, _ML + _H * (w - 2) + _MR)
            content_top += 1

        # ── Footer ────────────────────────────────────────────────────────
        hints = "    ".join(footer_hints)
        footer_row = h - 3
        stdscr.addstr(footer_row, 0, _ML + _H * (w - 2) + _MR)
        stdscr.addstr(footer_row + 1, 1, f"  {hints}"[: w - 2])

        content_bottom = footer_row - 1

        return content_top, content_bottom, 1, w - 2

    # ── Abstract ──────────────────────────────────────────────────────────

    @abstractmethod
    def _main(self, stdscr: "curses.window") -> T | None:  # pragma: no cover
        ...


# ─────────────────────────────────────────────────────────────────────────────
# FileBrowser
# ─────────────────────────────────────────────────────────────────────────────

class FileBrowser(_BaseTUIPanel[Path]):
    """Interactive file picker.

    Parameters
    ----------
    directory:
        Folder whose contents are listed.
    title:
        Text shown in the title bar.
    file_filter:
        Optional predicate applied to each ``Path`` in *directory*.
        Only entries for which it returns ``True`` are shown.
        Pass ``None`` to show all files (default).
    """

    _FOOTER = ["[↑↓]  Navigate", "[Enter]  Confirm", "[Esc]  Cancel"]

    def __init__(
        self,
        directory: Path,
        title: str = "File Browser",
        file_filter: Callable[[Path], bool] | None = None,
    ) -> None:
        super().__init__(title)
        self._directory = directory
        entries = sorted(directory.iterdir(), key=lambda p: p.name.lower())
        if file_filter is not None:
            entries = [p for p in entries if file_filter(p)]
        self._entries: list[Path] = entries

    def _main(self, stdscr: "curses.window") -> Path | None:
        curses.curs_set(0)
        curses.use_default_colors()

        selected = 0   # index into self._entries
        offset   = 0   # first visible entry index

        while True:
            h, w = stdscr.getmaxyx()

            top, bottom, left, right = self._draw_chrome(
                stdscr,
                self._FOOTER,
                extra_header_lines=1,
            )

            # Directory path in the extra header row
            dir_str = f"  📂 {self._directory.resolve()}"
            stdscr.addstr(2, 1, dir_str[: w - 2])

            visible_rows = bottom - top + 1

            # ── Empty state ───────────────────────────────────────────────
            if not self._entries:
                msg = "No file found."
                stdscr.addstr(
                    top + visible_rows // 2,
                    left + max(0, (right - left - len(msg)) // 2),
                    msg,
                )
                stdscr.refresh()
                key = stdscr.getch()
                if key in (27, ord("q")):
                    return None
                continue

            # Keep selected visible
            if selected < offset:
                offset = selected
            elif selected >= offset + visible_rows:
                offset = selected - visible_rows + 1

            # ── Render entries ────────────────────────────────────────────
            for row_idx in range(visible_rows):
                entry_idx = offset + row_idx
                if entry_idx >= len(self._entries):
                    break
                entry = self._entries[entry_idx]
                name = entry.name
                prefix = "   " if entry_idx == selected else "   "
                line = (prefix + name)[: right - left]
                attr = curses.A_REVERSE if entry_idx == selected else curses.A_NORMAL
                stdscr.addstr(top + row_idx, left, line.ljust(right - left), attr)

            stdscr.refresh()

            key = stdscr.getch()

            if key == curses.KEY_RESIZE:
                continue
            elif key == curses.KEY_UP and selected > 0:
                selected -= 1
            elif key == curses.KEY_DOWN and selected < len(self._entries) - 1:
                selected += 1
            elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
                return self._entries[selected]
            elif key in (27, ord("q")):   # Esc or q
                return None


# ─────────────────────────────────────────────────────────────────────────────
# TextInputPrompt
# ─────────────────────────────────────────────────────────────────────────────

class TextInputPrompt(_BaseTUIPanel[str]):
    """Full-screen text input dialog.

    Parameters
    ----------
    question:
        Label displayed above the input box (e.g. ``"Publisher"``).
    title:
        Text shown in the title bar.
    """

    _FOOTER = ["[Enter]  Confirm", "[Esc]  Cancel"]

    def __init__(self, question: str, hint: str = None, title: str = "Input") -> None:
        super().__init__(title)
        self._question = question
        self._hint = hint

    def _main(self, stdscr: "curses.window") -> str | None:
        curses.curs_set(1)
        curses.use_default_colors()

        buffer: list[str] = []

        while True:
            top, bottom, left, right = self._draw_chrome(stdscr, self._FOOTER)

            content_h = bottom - top + 1
            content_w = right - left

            # ── Vertically centre the question + input box ────────────────
            block_h = 4   # label row + top border + input row + bottom border
            start_row_label = top + max(0, (content_h - block_h) // 2)

            # Question label
            label = f"  {self._question}:"
            stdscr.addstr(start_row_label, left, label[: content_w])

            # Question hint
            if self._hint is not None:
                start_row_hint = start_row_label + 4
                hint = f" 💡 {self._hint}"
                # hint = f"  {self._hint}"
                stdscr.addstr(start_row_hint, left + 1, hint[: content_w], curses.A_ITALIC)

            # Input box borders
            box_left  = left + 2
            box_right = right - 2
            box_w     = box_right - box_left
            input_row = start_row_label + 2

            stdscr.addstr(start_row_label + 1, box_left, _TL + _H * box_w + _TR)
            stdscr.addstr(input_row,     box_left, _V)
            stdscr.addstr(input_row,     box_right + 1, _V)
            stdscr.addstr(start_row_label + 3, box_left, _BL + _H * box_w + _BR)

            # Current buffer text inside the box
            text = "".join(buffer)
            visible_text = text[max(0, len(text) - box_w):]
            stdscr.addstr(input_row, box_left + 2, visible_text.ljust(box_w - 1))

            # Position cursor
            cursor_col = box_left + 2 + min(len(visible_text), box_w - 1)
            stdscr.move(input_row, cursor_col)

            stdscr.refresh()

            key = stdscr.getch()

            if key == curses.KEY_RESIZE:
                continue
            elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
                return "".join(buffer)
            elif key == 27:  # Esc
                return None
            elif key in (curses.KEY_BACKSPACE, 127, 8):
                if buffer:
                    buffer.pop()
            elif 32 <= key <= 126:  # printable ASCII
                buffer.append(chr(key))
