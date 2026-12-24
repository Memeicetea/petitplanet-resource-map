"""Regression tests for the local, display-only last map."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import snapshot_server as server


class LastMapTests(unittest.TestCase):
    def test_save_only_display_fields_and_keep_last_good_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            terrain = Path(tmp, "terrain.json")
            last = Path(tmp, "last-map.json")
            with patch.multiple(server, TERRAIN=str(terrain), LAST_MAP=str(last)):
                meta = {
                    "grid_region": [10, 10, 1, 1], "grid_types_b64": "AA==",
                    "grid_heights_b64": "AA==", "grid_material_b64": "BQA=",
                    "grid_material_shape": [1, 1, 2], "map_id": "private",
                }
                terrain.write_text(json.dumps(meta), encoding="utf8")
                data = {
                    "player": {"uid": "private", "grid_xy": [10, 10]},
                    "entities": [
                        {"guid": "1", "category": "fish", "grid_xy": [10, 10], "raw": "private"},
                        {"guid": "2", "category": "otherplayer", "nickname": "private"},
                    ],
                    "fish_groups": [{
                        "shadow_guids": ["1"], "fish_config": 41001, "matched": True,
                        "quality": "gold", "star": 3, "logical_fish_id": "private",
                    }],
                }
                self.assertTrue(server.save_last_map(data))
                first = last.read_bytes()
                self.assertNotIn(b"private", first)
                saved = json.loads(first)
                self.assertEqual(saved["terrain"]["grid_material_b64"], "BQA=")
                self.assertEqual(len(saved["data"]["entities"]), 1)
                self.assertEqual(saved["data"]["fish_groups"][0]["star"], 3)
                self.assertTrue(saved["data"]["fish_groups"][0]["matched"])
                terrain.write_text("{}", encoding="utf8")
                self.assertFalse(server.save_last_map(data))
                self.assertEqual(last.read_bytes(), first)
