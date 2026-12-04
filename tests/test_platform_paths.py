from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fibonalgge.experiment import mb_ref_path, resolve_repo_path
from fibonalgge.platform_metrics import max_rss_kib


class PlatformPathTests(unittest.TestCase):
    def test_canonical_repo_wins_over_alias(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "Fibonalgge"
            root.mkdir()
            canonical = parent / "Malbolge-PureEpoch" / "candidates" / "sort.mal"
            alias = parent / "PureEpoch-2026-10-25" / "candidates" / "sort.mal"
            for path in (canonical, alias):
                path.parent.mkdir(parents=True)
                path.touch()
            relative = "../Malbolge-PureEpoch/candidates/sort.mal"
            self.assertEqual(resolve_repo_path(root, relative), canonical)
            canonical.unlink()
            self.assertEqual(resolve_repo_path(root, relative), alias)

    def test_override_keeps_path_inside_sibling(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "Fibonalgge"
            root.mkdir()
            sibling = Path(directory) / "external"
            expected = sibling / "candidates" / "sort.mal"
            with patch.dict(os.environ, {"ISYCO_SIBLING_PATH_MALBOLGE_PUREEPOCH": str(sibling)}):
                self.assertEqual(
                    resolve_repo_path(root, "../Malbolge-PureEpoch/candidates/sort.mal"),
                    expected,
                )

    def test_oracle_finds_exe(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "Fibonalgge"
            root.mkdir()
            oracle = parent / "BolgeForge" / "mb_ref.exe"
            oracle.parent.mkdir()
            oracle.touch()
            self.assertEqual(mb_ref_path(root), oracle)

    def test_rss_is_kib(self) -> None:
        self.assertGreater(max_rss_kib(), 0)


if __name__ == "__main__":
    unittest.main()
