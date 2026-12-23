# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import json

from odoo.exceptions import AccessError
from odoo.tests import users
from odoo.tests.common import TransactionCase, new_test_user


class TestRevisionAccess(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.owner = new_test_user(
            cls.env,
            login="ss_owner",
            groups="base.group_user,spreadsheet_oca.group_user",
        )
        cls.employee = new_test_user(
            cls.env, login="ss_employee", groups="base.group_user"
        )
        cls.spreadsheet = (
            cls.env["spreadsheet.spreadsheet"]
            .with_user(cls.owner)
            .create({"name": "Secret"})
        )
        cls.message = {
            "type": "REMOTE_REVISION",
            "clientId": "c1",
            "nextRevisionId": "r2",
            "serverRevisionId": "r1",
            "commands": [],
        }
        cls.spreadsheet.with_user(cls.owner).send_spreadsheet_message(cls.message)
        cls.revision = cls.env["spreadsheet.oca.revision"].search(
            [("res_id", "=", cls.spreadsheet.id)]
        )

    def test_owner_flow(self):
        sheet = self.spreadsheet.with_user(self.owner)
        self.assertEqual(len(sheet.get_spreadsheet_data()["revisions"]), 1)
        sheet.write({"spreadsheet_raw": sheet.spreadsheet_raw})
        self.assertFalse(self.revision.exists())

    @users("ss_employee")
    def test_employee_no_direct_access(self):
        self.env.invalidate_all()
        revision = self.env["spreadsheet.oca.revision"]
        with self.assertRaises(AccessError):
            revision.search_read([], ["commands"])
        with self.assertRaises(AccessError):
            revision.create({"model": "spreadsheet.spreadsheet", "res_id": 1})
        with self.assertRaises(AccessError):
            self.revision.with_env(self.env).write({"commands": json.dumps({})})
        with self.assertRaises(AccessError):
            self.revision.with_env(self.env).unlink()

    @users("ss_employee")
    def test_employee_no_access_through_spreadsheet(self):
        self.env.invalidate_all()
        sheet = self.spreadsheet.with_env(self.env)
        with self.assertRaises(AccessError):
            sheet.get_spreadsheet_data()
        with self.assertRaises(AccessError):
            sheet.send_spreadsheet_message(self.message)
        with self.assertRaises(AccessError):
            sheet.write({"spreadsheet_raw": {}})
        self.assertTrue(self.revision.exists())
