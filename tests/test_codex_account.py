"""Synthetic, isolated account files only. Run with unittest discovery."""
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import codex_collector as codex
import snapshot_server as server


class AccountHistoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.view = self.root / "star_map.json"
        self.owner = self.root / "star_map_owner.json"
        self.history = self.root / "star_map_101.json"
        self.other = self.root / "star_map_102.json"
        self.cache = self.root / "codex_objects.json"
        self.view.write_bytes(b'{"41001":2}')
        self.history.write_bytes(self.view.read_bytes())
        self.owner.write_bytes(b'{"uid":101}')
        self.other.write_bytes(b'{"41001":3}')
        self.cache.write_bytes(b'{}')
        for context in (
            patch.multiple(server, STATE=tmp.name, STARS=str(self.view),
                           CONFIG=str(self.root / "config.json")),
            patch.multiple(codex, STATE=tmp.name, STAR_PATH=str(self.view),
                           STAR_OWNER_PATH=str(self.owner), CACHE_PATH=str(self.cache)),
            patch.dict(os.environ, {"PP_PLAYER_UID": "101"}),
        ):
            context.start()
            self.addCleanup(context.stop)

    def saved(self):
        return {p.name: p.read_bytes() for p in self.root.iterdir()}

    def clear(self, version):
        handler = object.__new__(server.Handler)
        handler.server = SimpleNamespace(server_address=("127.0.0.1", 8791))
        handler.path = "/api/codex/cache/clear"
        handler.headers = {"Host": "localhost", "X-PetitPlanet-Action": "1",
                           "X-PetitPlanet-Codex-Version": version}
        with patch.object(handler, "_json") as reply:
            handler.do_POST()
        return reply.call_args.args[1]

    def version(self):
        return hashlib.sha256(self.owner.read_bytes() + b"\0" + self.view.read_bytes()).hexdigest()

    def test_clear_only_verified_history(self):
        other = self.other.read_bytes()
        self.assertTrue(self.clear(self.version())["ok"])
        self.assertEqual(self.saved(), {self.view.name: b"{}", self.other.name: other})

    def test_different_owner_same_stars_during_confirmation(self):
        version = self.version()
        self.other.write_bytes(self.view.read_bytes())
        self.owner.write_bytes(b'{"uid":102}')
        with patch.dict(os.environ, {"PP_PLAYER_UID": "102"}):
            old = self.saved()
            self.assertEqual(self.clear(version)["error"], "codex_view_changed")
            self.assertEqual(old, self.saved())

    def test_changed_view_same_owner_during_confirmation(self):
        version = self.version()
        codex._save_progress(101, {"41001": 3})
        old = self.saved()
        self.assertEqual(self.clear(version)["error"], "codex_view_changed")
        self.assertEqual(old, self.saved())

    def test_missing_conflicting_and_ambiguous_ownership(self):
        for owner in (b"{}", b"broken", b'{"uid":0}', b'{"uid":102}', None):
            if owner is None:
                self.owner.unlink()
            else:
                self.owner.write_bytes(owner)
            old = self.saved()
            self.assertEqual(server.clear_codex_cache()["error"], "codex_owner_unknown")
            self.assertEqual(old, self.saved())
        self.owner.write_bytes(b'{"uid":101}')
        self.history.write_bytes(b'{"41001":1}')
        self.assertEqual(server.clear_codex_cache()["error"], "codex_owner_unknown")

    def test_anonymous_capture_unsets_previous_owner(self):
        codex._save_progress(0, {"41001": 2})
        self.assertEqual(json.loads(self.owner.read_bytes()), {"uid": 0})
        self.assertEqual(server.clear_codex_cache()["error"], "codex_owner_unknown")
        self.assertTrue(self.history.exists() and self.other.exists())

    def test_failed_publication_restores_originals(self):
        old = self.saved()
        with patch.object(os, "replace", side_effect=PermissionError()):
            self.assertEqual(server.clear_codex_cache()["error"], "cache_clear_failed")
        self.assertEqual(old, self.saved())

    def test_locked_backup_after_publication_does_not_report_failed_clear(self):
        remove = os.remove

        def busy(path):
            if Path(path).name == self.history.name:
                raise PermissionError()
            remove(path)

        with patch.object(os, "remove", busy):
            result = self.clear(self.version())
        self.assertTrue(result["ok"] and result["cleared"] and result["cleanup_pending"])
        self.assertEqual(self.view.read_bytes(), b"{}")
        self.assertFalse(self.history.exists() or self.owner.exists() or self.cache.exists())
        self.assertEqual(self.other.read_bytes(), b'{"41001":3}')
        backups = list(self.root.glob(".codex-clear-*/*"))
        self.assertEqual([p.name for p in backups], [self.history.name])

    @unittest.skipUnless(os.name == "nt", "Windows read-only attribute")
    def test_windows_readonly_history(self):
        old = self.saved()
        self.history.chmod(stat.S_IREAD)
        self.addCleanup(self.history.chmod, stat.S_IWRITE)
        self.assertEqual(server.clear_codex_cache()["error"], "cache_clear_failed")
        self.assertEqual(old, self.saved())

    def test_bad_history_never_replaced_or_deleted(self):
        for data in (b"{", b"[]", b'{"41001":true}', b'{"41001":4}', b'{"41001":1.5}'):
            self.history.write_bytes(data)
            self.view.write_bytes(data)
            old = self.saved()
            with self.assertRaises(OSError):
                codex._save_progress(101, {"41001": 1})
            self.assertEqual(server.clear_codex_cache()["error"], "codex_owner_unknown")
            self.assertEqual(old, self.saved())

    def test_preserve_legacy_stars_and_do_not_import_other_history(self):
        self.history.write_text('{"41001":"2"}', encoding="utf-8-sig")
        codex._save_progress(101, {"41001": 1, "41002": 3})
        self.assertEqual(json.loads(self.history.read_bytes()), {"41001": 2, "41002": 3})
        self.assertEqual(self.view.read_bytes(), self.history.read_bytes())
        self.assertEqual(self.other.read_bytes(), b'{"41001":3}')
