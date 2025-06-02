# migrate field fix_qty  to fix_rate


def migrate(cr, version):
    if not version:
        return
    cr.execute(
        """
        ALTER TABLE app_commission
        ADD COLUMN IF NOT EXISTS fix_rate FLOAT;
    """
    )

    cr.execute(
        """
        UPDATE app_commission
        SET fix_rate = fix_qty
        WHERE fix_qty IS NOT NULL;
    """
    )
