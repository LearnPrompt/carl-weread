#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from carl_weread.config import ContextConfig, VALID_MODES, write_config


def default_config_path() -> Path:
    return Path.home() / ".config" / "carl-weread" / "config.toml"


def find_obsidian_vaults(home: Path | None = None) -> list[Path]:
    """Find common local Obsidian vault locations without reading note contents."""
    home = home or Path.home()
    roots = [
        home / "Library" / "Mobile Documents" / "iCloud~md~obsidian" / "Documents",
        home / "Documents",
        home,
    ]
    vaults: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        for marker in root.glob("*/.obsidian"):
            vault = marker.parent
            if vault not in seen:
                seen.add(vault)
                vaults.append(vault)
    return vaults


def main() -> int:
    parser = argparse.ArgumentParser(description="Configure carl-weread context mode.")
    parser.add_argument("--mode", choices=sorted(VALID_MODES), help="context mode")
    parser.add_argument("--path", type=Path, help="Obsidian vault or notes folder path for obsidian/folder mode")
    parser.add_argument("--auto-obsidian", action="store_true", help="Auto-detect a local Obsidian vault and use obsidian mode")
    parser.add_argument("--output", type=Path, default=default_config_path(), help="config file path")
    args = parser.parse_args()

    mode = args.mode
    path = args.path
    if args.auto_obsidian:
        vaults = find_obsidian_vaults()
        if not vaults:
            print("配置失败：没有找到 Obsidian vault，请改用 --mode obsidian --path <vault>", file=sys.stderr)
            return 2
        mode = "obsidian"
        path = vaults[0]
    if mode is None:
        print("配置失败：请提供 --mode，或使用 --auto-obsidian", file=sys.stderr)
        return 2

    try:
        write_config(ContextConfig(mode=mode, path=path), args.output)
    except ValueError as exc:
        print(f"配置失败：{exc}", file=sys.stderr)
        return 2

    print(f"已写入配置：{args.output.expanduser()}")
    print("提示：API Key 可通过 scripts/setup_api_key.py 写入私有 key 文件，不会写入配置文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
