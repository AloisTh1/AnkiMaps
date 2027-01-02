"""Checks GitHub for a new version at startup and installs it on a click. Same file as the launcher."""

from __future__ import annotations

import hashlib
import io
import json
from concurrent.futures import Future
from pathlib import Path
from typing import Callable

from anki.httpclient import HttpClient
from aqt import mw
from aqt.addons import InstallError
from aqt.utils import MessageBox, showWarning, tooltip


def numbers(version: str) -> list[int]:
    return [int(part) for part in version.removeprefix("v").split(".")]


def installed(folder: str) -> str:
    manifest = json.loads((Path(mw.addonManager.addonsFolder(folder)) / "manifest.json").read_text(encoding="utf-8"))
    return manifest.get("human_version") or manifest["version"]


def newer(release: dict, folder: str) -> bool:
    # A link leads to somebody's code, which an update would replace.
    return not Path(mw.addonManager.addonsFolder(folder)).is_symlink() and numbers(release["tag_name"]) > numbers(installed(folder))


def get(url: str) -> bytes:
    with HttpClient() as client:
        client.timeout = 30
        response = client.get(url)
        response.raise_for_status()
        return client.stream_content(response)


def asset(release: dict) -> dict:
    return next(file for file in release["assets"] if file["name"].endswith(".ankiaddon"))


def download(file: dict) -> bytes:
    data = get(file["browser_download_url"])
    if "sha256:" + hashlib.sha256(data).hexdigest() != file["digest"]:
        raise ValueError("the file isn't the one published on GitHub")
    return data


def install(name: str, release: dict, folder: str, done: Callable[[], None] = lambda: None) -> None:
    def on_download(future: Future) -> None:
        try:
            result = mw.addonManager.install(io.BytesIO(future.result()), {"package": folder})  # a copy from AnkiWeb has a number as folder
            if isinstance(result, InstallError):
                raise ValueError(result.errmsg)
        except Exception as error:
            showWarning(f"{name} couldn't be installed: {error}.")
            return
        tooltip(f"{name} is installed. Restart Anki to use it.", period=8000)
        done()

    mw.taskman.with_progress(lambda: download(asset(release)), on_download, label=f"Downloading {name}…", uses_collection=False)


def check(name: str, folder: str, repo: str) -> None:
    """At startup, asks before installing. Without internet, nothing happens."""
    def on_fetch(future: Future) -> None:
        if error := future.exception():
            print(f"{name}: no update check: {error}")
            return
        release = future.result()
        if newer(release, folder):
            MessageBox(
                f"{name} {release['tag_name'].removeprefix('v')} is available. You have {installed(folder)}.",
                title=name, buttons=["Update", "Later"],
                callback=lambda choice: install(name, release, folder) if choice == 0 else None,
            )

    mw.taskman.run_in_background(
        lambda: json.loads(get(f"https://api.github.com/repos/AloisTh1/{repo}/releases/latest")),
        on_fetch, uses_collection=False,
    )
