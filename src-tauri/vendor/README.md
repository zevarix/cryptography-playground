# GLib security regression and retired backport

[GHSA-wrw7-89jp-8q8g](https://github.com/advisories/GHSA-wrw7-89jp-8q8g) affects
GLib versions from 0.15.0 up to (but not including) 0.20.0. The original Tauri 2.12
Linux/BSD dependency graph required GLib 0.18.5, so the project retained a
checksum-verified backport of the upstream iterator fix.

Tauri 2.13 and its GTK 0.19 dependencies now resolve registry GLib and
glib-macros 0.22.11. The upstream implementation retains the mutable output
pointer correction; the local path patch is no longer selected. The historical
vendored source, license, checksum and provenance remain available at
[the last backport-bearing revision](https://github.com/zevarix/cryptography-playground/blob/f33b4fdc4533407711eb428febaffdd58fd339f3/src-tauri/vendor/README.md).

The optimized iterator regression in `tests/glib-regression` retains its original
behavioral assertions. `ci/check_glib.py` requires one fixed upstream registry
GLib and matching macro family in each Linux dependency graph, with identical
resolved GLib and macro versions in the application and regression harness.
Native Linux build and smoke tests remain required.
