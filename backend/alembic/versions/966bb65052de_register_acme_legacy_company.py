"""register Acme legacy company

Revision ID: 966bb65052de
Revises: 7db0fa092a36
Create Date: 2026-11-03 23:47:13.604729

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '966bb65052de'
down_revision: Union[str, Sequence[str], None] = '7db0fa092a36'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.execute("""
        INSERT INTO companies (
            company_name,
            registration_code,
            business_email,
            approval_status
        )
        VALUES (
            'Acme Logistics Corp',
            'ACME-LEGACY-001',
            'admin@dispatchiq.com',
            'Approved'
        );
    """)


def downgrade() -> None:
    op.execute("""
        DELETE FROM companies
        WHERE registration_code = 'ACME-LEGACY-001';
    """)
