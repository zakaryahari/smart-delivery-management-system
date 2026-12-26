"""Ajout des comptes et contraintes de profils."""

from alembic import op
import sqlalchemy as sa

revision = "c271_auth_utilisateurs"
down_revision = "bf6635479e35"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "utilisateurs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("mot_de_passe_hash", sa.String(255), nullable=False),
        sa.Column(
            "role",
            sa.Enum(
                "GESTIONNAIRE",
                "LIVREUR",
                "CLIENT_EXPEDITEUR",
                name="role",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column(
            "actif", sa.Boolean(), nullable=False, server_default=sa.true()
        ),
        sa.Column(
            "date_creation",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "id_livreur",
            sa.Integer(),
            sa.ForeignKey("livreurs.id"),
            unique=True,
        ),
        sa.Column(
            "id_client_expediteur",
            sa.Integer(),
            sa.ForeignKey("clients_expediteurs.id"),
            unique=True,
        ),
        sa.CheckConstraint(
            "(role = 'GESTIONNAIRE' AND id_livreur IS NULL AND id_client_expediteur IS NULL) OR "
            "(role = 'LIVREUR' AND id_livreur IS NOT NULL AND id_client_expediteur IS NULL) OR "
            "(role = 'CLIENT_EXPEDITEUR' AND id_client_expediteur IS NOT NULL AND id_livreur IS NULL)",
            name="ck_utilisateur_profil",
        ),
        sa.CheckConstraint(
            "email = lower(trim(email))", name="ck_utilisateur_email"
        ),
    )
    op.create_index(
        "ix_utilisateurs_email", "utilisateurs", ["email"], unique=True
    )


def downgrade() -> None:
    op.drop_index("ix_utilisateurs_email", table_name="utilisateurs")
    op.drop_table("utilisateurs")
