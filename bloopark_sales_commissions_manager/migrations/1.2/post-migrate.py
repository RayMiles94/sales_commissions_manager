from odoo import api, SUPERUSER_ID

def migrate(cr, version):
    if not version:
        return

    # Step 0: Ensure referential integrity for old_fix_qty
    cr.execute("""
        SELECT constraint_name, table_name
        FROM information_schema.constraint_column_usage
        WHERE column_name = 'old_fix_qty' AND table_name != 'app_commission';
    """)
    fks = cr.fetchall()
    for fk in fks:
        # Log any dependent foreign keys
        print(f"Foreign key {fk[0]} found on table {fk[1]}. Ensure it's handled before migration.")

    # Step 1: Add the new `fix_rate` column if not already present
    cr.execute("""
        ALTER TABLE app_commission
        ADD COLUMN IF NOT EXISTS fix_rate FLOAT;
    """)

    # Step 2: Copy old values from `old_fix_qty` (renamed in pre-migration)
    cr.execute("""
        UPDATE app_commission
        SET fix_rate = old_fix_qty
        WHERE old_fix_qty IS NOT NULL;
    """)

    # Step 3: Drop the old column after migration (only if no dependent FKs)
    if not fks:
        cr.execute("""
            ALTER TABLE app_commission
            DROP COLUMN IF EXISTS old_fix_qty;
        """)

    # Step 4: Normalize data using Odoo ORM
    env = api.Environment(cr, SUPERUSER_ID, {})

    commissions = env['app.commission'].search([])

    for commission in commissions:
        # Normalize categories
        if commission.commission_category not in ['individual', 'splitting', 'leader', 'regional']:
            commission.commission_category = 'individual'

        # Set defaults if missing
        if not commission.fix_rate:
            commission.fix_rate = 10
        if not commission.unit_qty:
            commission.unit_qty = 0.1

        if commission.state not in ['draft', 'active', 'done']:
            commission.state = 'draft'
