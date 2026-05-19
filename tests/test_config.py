import subprocess
import sys
from pathlib import Path
import stat

import pytest

from carl_weread.config import ContextConfig, load_config, write_config


ROOT = Path(__file__).resolve().parents[1]


def test_write_and_load_folder_config_without_storing_api_key(tmp_path, monkeypatch):
    notes = tmp_path / "notes"
    notes.mkdir()
    config_path = tmp_path / "carl-weread.toml"
    monkeypatch.setenv("WEREAD_API_KEY", "wrk-secret-should-not-be-written")

    write_config(ContextConfig(mode="folder", path=notes), config_path)

    raw = config_path.read_text(encoding="utf-8")
    assert "mode = \"folder\"" in raw
    assert str(notes) in raw
    assert "wrk-secret" not in raw

    loaded = load_config(config_path)
    assert loaded.mode == "folder"
    assert loaded.path == notes


def test_file_based_modes_require_path(tmp_path):
    with pytest.raises(ValueError, match="path is required"):
        write_config(ContextConfig(mode="obsidian"), tmp_path / "config.toml")


def test_chat_and_weread_only_modes_do_not_require_path(tmp_path):
    chat_path = tmp_path / "chat.toml"
    write_config(ContextConfig(mode="chat"), chat_path)
    assert load_config(chat_path).path is None

    weread_path = tmp_path / "weread.toml"
    write_config(ContextConfig(mode="weread-only"), weread_path)
    assert load_config(weread_path).path is None


def test_setup_script_writes_config_non_interactively(tmp_path):
    notes = tmp_path / "notes"
    notes.mkdir()
    output = tmp_path / "config.toml"

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "setup.py"),
            "--mode",
            "folder",
            "--path",
            str(notes),
            "--output",
            str(output),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0
    assert "已写入配置" in result.stdout
    assert load_config(output).mode == "folder"


def test_setup_script_requires_mode_or_auto(tmp_path):
    output = tmp_path / "config.toml"

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "setup.py"),
            "--output",
            str(output),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 2
    assert "请提供 --mode" in result.stderr


def test_setup_script_auto_detects_icloud_obsidian_vault(tmp_path):
    vault = tmp_path / "Library" / "Mobile Documents" / "iCloud~md~obsidian" / "Documents" / "main"
    (vault / ".obsidian").mkdir(parents=True)
    output = tmp_path / "config.toml"

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "setup.py"),
            "--auto-obsidian",
            "--output",
            str(output),
        ],
        cwd=ROOT,
        env={"HOME": str(tmp_path)},
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0
    loaded = load_config(output)
    assert loaded.mode == "obsidian"
    assert loaded.path == vault


def test_setup_api_key_script_writes_private_key_file(tmp_path):
    output = tmp_path / "api_key"

    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "setup_api_key.py"),
            "--stdin",
            "--output",
            str(output),
        ],
        input="wrk-test-key\n",
        cwd=ROOT,
        text=True,
        capture_output=True,
    )

    assert result.returncode == 0
    assert output.read_text(encoding="utf-8") == "wrk-test-key\n"
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    assert "wrk-test-key" not in result.stdout
