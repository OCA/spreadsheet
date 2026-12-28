# Copyright 2022 CreuBlanca
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestSpreadsheetDashboardShare(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.group = cls.env["spreadsheet.dashboard.group"].create(
            {"name": "Test Section"}
        )
        cls.dashboard = cls.env["spreadsheet.dashboard"].create(
            {
                "name": "Test Dashboard",
                "dashboard_group_id": cls.group.id,
                "spreadsheet_data": json.dumps({}),
            }
        )

    def _create_share(self, name="Test Share"):
        return self.env["spreadsheet.dashboard.share"].create(
            {
                "name": name,
                "dashboard_id": self.dashboard.id,
                "spreadsheet_data": json.dumps({}),
            }
        )

    def test_share_defaults_and_group(self):
        """Share links are active by default and expose dashboard_group_id."""
        share = self._create_share()
        self.assertTrue(share.active)
        self.assertEqual(share.dashboard_group_id, self.group)
        self.assertTrue(share.access_token)

    def test_archive_rotates_access_token(self):
        """Archiving a share link rotates access_token; other writes do not."""
        share = self._create_share()
        old_token = share.access_token

        share.write({"name": "Updated Share"})
        self.assertEqual(share.access_token, old_token)

        share.write({"active": False})
        self.assertFalse(share.active)
        self.assertNotEqual(share.access_token, old_token)

        rotated_token = share.access_token
        share.write({"active": True})
        self.assertTrue(share.active)
        self.assertEqual(share.access_token, rotated_token)

    def test_multi_archive_unique_tokens(self):
        """Archiving multiple share links assigns a unique token to each."""
        share_1 = self._create_share("Share 1")
        share_2 = self._create_share("Share 2")
        old_tokens = (share_1.access_token, share_2.access_token)

        (share_1 | share_2).write({"active": False})
        self.assertNotEqual(share_1.access_token, old_tokens[0])
        self.assertNotEqual(share_2.access_token, old_tokens[1])
        self.assertNotEqual(share_1.access_token, share_2.access_token)
