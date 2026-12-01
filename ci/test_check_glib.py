"""Exercise the GLib advisory and exact-regression-graph guard."""

import unittest

from check_glib import REGISTRY, check_graphs


def graph(version="0.22.11", macro_version=None, source=REGISTRY):
    packages = [
        {"name": "glib", "version": version, "source": source, "id": "glib"},
        {"name": "glib-macros", "version": macro_version or version,
         "source": REGISTRY, "id": "macros"},
    ]
    return {"packages": packages,
            "resolve": {"nodes": [{"id": package["id"]} for package in packages]}}


class GlibGraphTests(unittest.TestCase):
    def test_fixed_registry_graph_shared_by_both(self):
        self.assertEqual(check_graphs(graph(), graph()), ((0, 22, 11), (0, 22, 11)))

    def test_vulnerable_registry_release_rejected(self):
        with self.assertRaisesRegex(ValueError, "below"):
            check_graphs(graph("0.18.5"), graph("0.18.5"))

    def test_local_patch_rejected(self):
        with self.assertRaisesRegex(ValueError, "registry glib"):
            check_graphs(graph(source=None), graph())

    def test_different_harness_patch_rejected(self):
        with self.assertRaisesRegex(ValueError, "same GLib"):
            check_graphs(graph(), graph("0.22.10"))

    def test_mismatched_macro_family_rejected(self):
        with self.assertRaisesRegex(ValueError, "families differ"):
            check_graphs(graph(macro_version="0.18.5"), graph())

    def test_prerelease_does_not_pass_security_gate(self):
        with self.assertRaisesRegex(ValueError, "stable numeric"):
            check_graphs(graph("0.20.0-alpha.1"), graph())

    def test_duplicate_selected_glib_rejected(self):
        candidate = graph()
        candidate["packages"].append(
            {"name": "glib", "version": "0.18.5", "source": REGISTRY, "id": "old"}
        )
        candidate["resolve"]["nodes"].append({"id": "old"})
        with self.assertRaisesRegex(ValueError, "exactly one"):
            check_graphs(candidate, graph())

    def test_unselected_package_cannot_satisfy_gate(self):
        candidate = graph()
        candidate["resolve"]["nodes"] = [{"id": "macros"}]
        with self.assertRaisesRegex(ValueError, "exactly one"):
            check_graphs(candidate, graph())
