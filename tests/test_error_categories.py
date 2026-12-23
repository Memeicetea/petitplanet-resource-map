"""Offline diagnosis checks with synthetic worker replies and no game access."""
import errno
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

import capture_diagnostics as diag
import snapshot_server as server


class ErrorCategoryTests(unittest.TestCase):
    def test_diagnostic_version_matches_launcher(self):
        project = Path(__file__).resolve().parents[1] / "launcher" / "ResourceMapLauncher.csproj"
        self.assertEqual(diag.APP_VERSION, "v" + ET.parse(project).findtext(".//Version"))

    def test_error_namespace_and_legacy_kind(self):
        denied = PermissionError(errno.EACCES, "PssCaptureSnapshot")
        denied.winerror = 5
        for exc, code, category, kind in [
            (denied, 5, "permission", "permission"),
            (OSError(errno.EIO, "I/O"), 5, "files", "other"),
            (RuntimeError("OSError: [Errno 5] I/O"), 5, "files", "other"),
            (PermissionError(errno.EACCES, "denied", "out.tmp"), errno.EACCES, "files", "other"),
            (RuntimeError("PssCaptureSnapshot WinError 5"), 5, "permission", "permission"),
            (RuntimeError("PssCaptureSnapshot [WinError 50]"), 50, "snapshot", "other"),
            (RuntimeError("PssCaptureSnapshot"), None, "snapshot", "other"),
            (RuntimeError("[WinError 1450] PssCaptureSnapshot"), 1450, "system_resources", "other"),
            (RuntimeError("[WinError 1455] PssCaptureSnapshot"), 1455, "commit_limit", "commit_limit"),
            (RuntimeError("[WinError 112]"), 112, "disk", "other"),
            (RuntimeError("[WinError 39]"), 39, "disk", "other"),
            (RuntimeError("[WinError 28]"), 28, "other", "other"),
            (OSError(errno.ENOSPC, "no space"), errno.ENOSPC, "disk", "other"),
            (OSError(errno.ENOMEM, "allocation"), errno.ENOMEM, "process_memory", "other"),
            (RuntimeError("[WinError 8]"), 8, "process_memory", "other"),
            (RuntimeError("[WinError 14]"), 14, "process_memory", "other"),
            (MemoryError(), None, "process_memory", "other"),
            (TimeoutError(), None, "timeout", "other"),
            (RuntimeError("snapshot produced no state: player not ready"), None, "not_ready", "other"),
            (RuntimeError("audit failed"), None, "audit", "other"),
        ]:
            with self.subTest(error=str(exc)):
                self.assertEqual(diag.classify_error(exc), {
                    "code": code, "category": category, "legacy_kind": kind})

    def test_worker_diagnosis_reaches_both_apis(self):
        def fail(args, **kwargs):
            if record is not None:
                path = Path(args[args.index("--output") + 1])
                path.write_text(json.dumps(record), encoding="utf8")
            worker = Mock(returncode=1)
            worker.communicate.return_value = (line, "")
            worker.poll.return_value = 1
            return worker

        with tempfile.TemporaryDirectory() as folder, \
                patch.multiple(server, STATE=folder, _busy=False, _codex_busy=False,
                               _stopping=False, _last_error="", _last_error_kind="",
                               _last_error_category="", _last_error_code=None), \
                patch.object(server, "_memory_context", return_value={}), \
                patch.object(server, "_assign_capture_job", return_value=False), \
                patch.object(server, "_record_capture_failure"), \
                patch.object(server.subprocess, "Popen", side_effect=fail):
            for record, line, category, code in [
                ({"__worker_error__": "RuntimeError: snapshot produced no state: player not ready",
                  "__worker_category__": "not_ready"}, "", "not_ready", None),
                ({"__worker_error__": "PermissionError: [WinError 5] denied",
                  "__worker_category__": "files", "__worker_code__": 5}, "", "files", 5),
                ({"__worker_error__": "OSError: PssCaptureSnapshot",
                  "__worker_code__": 1450}, "", "system_resources", 1450),
                (None, "OSError: [Errno 28] no space", "disk", 28),
                (None, "MemoryError: allocation failed", "process_memory", None),
                (None, "previous [WinError 1455]\nRuntimeError: unknown", "other", None),
            ]:
                with self.subTest(category=category):
                    for call in (server.capture_now, server.codex_capture_now):
                        result = call()
                        self.assertFalse(result["ok"])
                        self.assertEqual(result["error_category"], category)
                        self.assertEqual(result["error_kind"], "other")
                        self.assertEqual(result["error_code"], code)
                    self.assertEqual(server.status()["last_error_category"], category)

    def test_auto_pause_is_preserved(self):
        for message in ("snapshot produced no state: player not ready", "PssCaptureSnapshot", "PssCaptureSnapshot [WinError 5]",
                        "[WinError 1450]", "[WinError 1455]", "[Errno 5] I/O"):
            info = diag.classify_error(RuntimeError(message))
            result = dict(ok=False, error=message, error_kind=info["legacy_kind"],
                          error_category=info["category"])
            stop = Mock(spec=threading.Event)
            stop.is_set.return_value = False
            stop.wait.return_value = True
            with self.subTest(message=message), \
                    patch.multiple(server, _auto_on=True, _stopping=False, _auto_failures=0, _auto_captures=0), \
                    patch.object(server, "_game_started_recently", return_value=False), \
                    patch.object(server, "capture_now", return_value=result) as capture, \
                    patch.object(server, "set_auto") as pause:
                server._auto_loop(stop)
                capture.assert_called_once()
                if info["category"] in ("files", "not_ready"):
                    pause.assert_not_called()
                    stop.wait.assert_called_once()
                else:
                    pause.assert_called_once_with(False)


if __name__ == "__main__":
    unittest.main()
