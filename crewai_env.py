"""Local environment setup needed before importing CrewAI."""

from __future__ import annotations

import os
from pathlib import Path

import appdirs


PROJECT_DIR = Path(__file__).resolve().parent
LOCAL_CREWAI_APPDATA = PROJECT_DIR / ".crewai_local_appdata"
LOCAL_CREWAI_CACHE = PROJECT_DIR / ".crewai_cache"

# CrewAI creates local storage during import. Keeping it inside the project
# makes the workshop app friendlier on restricted Windows machines.
os.environ["LOCALAPPDATA"] = str(LOCAL_CREWAI_APPDATA)
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")


def _local_user_data_dir(
    appname: str | None = None,
    appauthor: str | bool | None = None,
    version: str | None = None,
    roaming: bool = False,
) -> str:
    path = LOCAL_CREWAI_APPDATA
    if appauthor:
        path = path / str(appauthor)
    if appname:
        path = path / appname
    if version:
        path = path / version
    return str(path)


def _local_user_cache_dir(
    appname: str | None = None,
    appauthor: str | bool | None = None,
    version: str | None = None,
    opinion: bool = True,
) -> str:
    path = LOCAL_CREWAI_CACHE
    if appauthor:
        path = path / str(appauthor)
    if appname:
        path = path / appname
    if version:
        path = path / version
    return str(path)


appdirs.user_data_dir = _local_user_data_dir
appdirs.user_cache_dir = _local_user_cache_dir
