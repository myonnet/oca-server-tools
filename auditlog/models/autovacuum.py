# Copyright 2016 ABF OSIELL <https://osiell.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import logging
from datetime import datetime, timedelta

from odoo import models, fields, api


_logger = logging.getLogger(__name__)


class AuditlogAutovacuum(models.TransientModel):
    _name = 'auditlog.autovacuum'
    _description = "Auditlog - Delete old logs"

    @api.model
    def autovacuum(self, days):
        """Delete all logs older than ``days``. This includes:
            - CRUD logs (create, read, write, unlink)
            - HTTP requests
            - HTTP user sessions

        Called from a cron.
        """
        days = (days > 0) and int(days) or 0
        deadline = datetime.now() - timedelta(days=days)
        data_tables = (
            'auditlog.log',
            'auditlog.http.request',
            'auditlog.http.session',
        )
        for data_table in data_tables:
            self.env.cr.execute("delete from %s where create_date <= '%s'" % (data_table,
                                                                              fields.Datetime.to_string(deadline)))
            _logger.info(
                "AUTOVACUUM - '%s'",
                data_table)
        return True
