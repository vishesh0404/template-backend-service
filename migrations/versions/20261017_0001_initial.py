"""Initial migration.

The template intentionally creates no business tables. Product repositories
add their own revisions after generation.
"""

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
