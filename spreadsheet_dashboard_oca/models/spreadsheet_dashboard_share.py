# Copyright 2022 CreuBlanca
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import uuid

from odoo import fields, models


class SpreadsheetDashboardShare(models.Model):
    _inherit = "spreadsheet.dashboard.share"

    active = fields.Boolean(default=True)
    dashboard_group_id = fields.Many2one(
        related="dashboard_id.dashboard_group_id",
        store=True,
    )

    def write(self, vals):
        """Rotate access_token when archiving to retract access immediately."""
        res = super().write(vals)
        if "active" in vals and not vals["active"] and "access_token" not in vals:
            for record in self:
                record.access_token = str(uuid.uuid4())
        return res
