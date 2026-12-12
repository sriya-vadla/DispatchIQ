"""seed authorization roles

Revision ID: b9e2a1c7d4f8
Revises: 4f6c9d07a2b1
"""

from alembic import op


revision = "b9e2a1c7d4f8"
down_revision = "4f6c9d07a2b1"
branch_labels = None
depends_on = None


ROLE_DESCRIPTIONS = {
    "Super Admin": "Platform-wide DispatchIQ administrator",
    "Admin": "Company administrator with full operational access",
    "Operations Director": "Company operations leader with full operational access",
    "CEO": "Company executive with operational read access",
    "Business Analyst": "Company analyst with operational read access",
    "Customer Success Manager": "Company customer-success manager",
    "Support Agent": "Company support agent with operational read access",
}


def upgrade() -> None:
    """Create every database role used by the authorization policy.

    Roles are global reference data, so this is deliberately idempotent for
    databases where some roles were seeded before this migration was added.
    """
    for role_name, description in ROLE_DESCRIPTIONS.items():
        escaped_role_name = role_name.replace("'", "''")
        escaped_description = description.replace("'", "''")
        op.execute(
            "INSERT INTO roles (role_name, description) "
            f"SELECT '{escaped_role_name}', '{escaped_description}' "
            "WHERE NOT EXISTS ("
            "SELECT 1 FROM roles "
            f"WHERE role_name = '{escaped_role_name}'"
            ")"
        )


def downgrade() -> None:
    # Do not remove reference roles: they can predate this migration or be
    # assigned to users when a downgrade is requested.
    pass
