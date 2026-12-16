"""Điểm khởi chạy chính của ứng dụng (Checklist 01 - if __name__ == '__main__')."""

from __future__ import annotations

from rpg_game.ui.cli import run_cli


def main() -> None:
    """Khởi chạy trò chơi."""
    run_cli()


if __name__ == "__main__":
    main()
