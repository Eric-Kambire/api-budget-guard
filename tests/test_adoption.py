import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from tools import adoption


class AdoptionTests(unittest.TestCase):
    @patch.object(adoption, "get")
    def test_unique_public_authors(self, get):
        now = datetime(2024, 2, 29, 12, tzinfo=timezone.utc)
        self.assertEqual(adoption.last_year(now).day, 28)
        row = {"merged_at": "2024-01-01T00:00:00Z",
               "user": {"id": 1, "type": "User", "login": "dev"}}
        get.return_value = [row, row, dict(row, merged_at=None),
                            dict(row, merged_at="2023-01-01T00:00:00Z"),
                            dict(row, user={"type": "Bot"}),
                            dict(row, user={"type": "User", "login": "NewFlipper"}),
                            dict(row, user=None)]
        self.assertEqual(adoption.contributors(now), {"merged_prs": 5, "estimated_external_authors": 1})

    @patch.object(adoption, "get")
    def test_downloads_check_repository(self, get):
        get.return_value = {"info": {"project_urls": None}}
        with self.assertRaises(ValueError):
            adoption.downloads()
        get.side_effect = [{"info": {"project_urls": {"Repository": "https://github.com/" + adoption.REPO}}},
                           {"data": {"last_month": 10}}]
        self.assertEqual(adoption.downloads(), 10)
