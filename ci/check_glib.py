"""Require a fixed, registry GLib shared by the app and the regression harness."""

import json
from pathlib import Path
import re
import subprocess

REGISTRY = "registry+https://github.com/rust-lang/crates.io-index"
# GHSA-wrw7-89jp-8q8g affects >=0.15.0, <0.20.0.
FIRST_FIXED = (0, 20, 0)


def stable_version(version):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Expected a stable numeric version, got {version!r}")
    return tuple(int(part) for part in version.split("."))


def selected_package(metadata, name, label):
    selected = {node["id"] for node in metadata["resolve"]["nodes"]}
    matches = [
        package for package in metadata["packages"]
        if package["name"] == name and package["id"] in selected
    ]
    if len(matches) != 1 or matches[0]["source"] != REGISTRY:
        raise ValueError(f"{label}: expected exactly one registry {name}")
    return stable_version(matches[0]["version"])


def check_graphs(application, regression):
    def family(metadata, label):
        glib = selected_package(metadata, "glib", label)
        macros = selected_package(metadata, "glib-macros", label)
        if glib < FIRST_FIXED:
            raise ValueError(f"{label}: GLib is below the advisory's fixed version")
        if glib[:2] != macros[:2]:
            raise ValueError(f"{label}: GLib and glib-macros families differ")
        return glib, macros

    app = family(application, "application")
    harness = family(regression, "regression")
    if app != harness:
        raise ValueError("Application and regression must test the same GLib and macro versions")
    return app


def metadata(manifest):
    return json.loads(subprocess.check_output([
        "cargo", "metadata", "--format-version", "1", "--locked",
        "--manifest-path", str(manifest),
        "--filter-platform", "x86_64-unknown-linux-gnu",
    ], text=True))


def main():
    root = Path(__file__).resolve().parent.parent
    try:
        glib, macros = check_graphs(
            metadata(root / "src-tauri/Cargo.toml"),
            metadata(root / "tests/glib-regression/Cargo.toml"),
        )
    except ValueError as error:
        raise SystemExit(str(error)) from error
    print("Application and regression use registry GLib "
          + ".".join(map(str, glib)) + " with glib-macros "
          + ".".join(map(str, macros)) + ".")


if __name__ == "__main__":
    main()
