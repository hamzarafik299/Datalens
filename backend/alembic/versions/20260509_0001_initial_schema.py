"""Initial DataLens schema.

Revision ID: 20260509_0001
Revises:
Create Date: 2026-05-09 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "20260509_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")

    user_role = sa.Enum("admin", "analyst", "viewer", name="user_role")
    job_status = sa.Enum("pending", "running", "completed", "failed", name="jobstatus")
    user_role.create(op.get_bind(), checkfirst=True)
    job_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", user_role, nullable=False, server_default="viewer"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "products_raw",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source", sa.String(length=100), nullable=False),
        sa.Column("product_name", sa.String(length=500), nullable=False),
        sa.Column("product_description", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=255), nullable=True),
        sa.Column("price_original", sa.Float(), nullable=True),
        sa.Column("price_mad", sa.Float(), nullable=True),
        sa.Column("currency", sa.String(length=20), nullable=True),
        sa.Column("rating", sa.Float(), nullable=True),
        sa.Column("reviews_count", sa.Integer(), nullable=True),
        sa.Column("orders_count", sa.Integer(), nullable=True),
        sa.Column("likes", sa.Integer(), nullable=True),
        sa.Column("comments", sa.Integer(), nullable=True),
        sa.Column("shares", sa.Integer(), nullable=True),
        sa.Column("tiktok_views", sa.Integer(), nullable=True),
        sa.Column("image_url", sa.String(length=1000), nullable=True),
        sa.Column("product_url", sa.String(length=1000), nullable=True),
        sa.Column("scraped_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.create_index("ix_products_raw_source", "products_raw", ["source"], unique=False)
    op.create_index("ix_products_raw_category", "products_raw", ["category"], unique=False)
    op.create_index("ix_products_raw_price_mad", "products_raw", ["price_mad"], unique=False)
    op.create_index("ix_products_raw_scraped_at", "products_raw", ["scraped_at"], unique=False)

    op.create_table(
        "products_scored",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cluster_key", sa.String(length=255), nullable=False),
        sa.Column("source_primary", sa.String(length=100), nullable=False),
        sa.Column("source_product_ids", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
        sa.Column("source_urls", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("image_url", sa.String(length=1000), nullable=True),
        sa.Column("product_url", sa.String(length=1000), nullable=True),
        sa.Column("product_name_clean", sa.String(length=500), nullable=False),
        sa.Column("category_normalized", sa.String(length=100), nullable=False),
        sa.Column("price_mad", sa.Numeric(12, 2), nullable=False),
        sa.Column("rating_avg", sa.Float(), nullable=False, server_default="0"),
        sa.Column("reviews_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("orders_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("likes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("comments", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("shares", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tiktok_views", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("winning_score", sa.Float(), nullable=False),
        sa.Column("score_popularity", sa.Float(), nullable=False),
        sa.Column("score_social", sa.Float(), nullable=False),
        sa.Column("score_trend", sa.Float(), nullable=False),
        sa.Column("score_price", sa.Float(), nullable=False),
        sa.Column("score_unicity", sa.Float(), nullable=False),
        sa.Column("affordability_index", sa.Float(), nullable=False, server_default="0"),
        sa.Column("competition_index", sa.Float(), nullable=False, server_default="0"),
        sa.Column("originality_index", sa.Float(), nullable=False, server_default="0"),
        sa.Column("trend_7d", sa.Float(), nullable=False, server_default="0"),
        sa.Column("trend_30d", sa.Float(), nullable=False, server_default="0"),
        sa.Column("trend_90d", sa.Float(), nullable=False, server_default="0"),
        sa.Column("tags", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("score_explanation", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("computed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("cluster_key", name="uq_products_scored_cluster_key"),
    )
    op.create_index("ix_products_scored_cluster_key", "products_scored", ["cluster_key"], unique=False)
    op.create_index("ix_products_scored_source_primary", "products_scored", ["source_primary"], unique=False)
    op.create_index("ix_products_scored_category_normalized", "products_scored", ["category_normalized"], unique=False)
    op.create_index("ix_products_scored_price_mad", "products_scored", ["price_mad"], unique=False)
    op.create_index("ix_products_scored_winning_score", "products_scored", ["winning_score"], unique=False)
    op.create_index("ix_products_scored_computed_at", "products_scored", ["computed_at"], unique=False)

    op.create_table(
        "product_duplicate_matches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cluster_key", sa.String(length=255), nullable=False),
        sa.Column("raw_product_id", sa.Integer(), sa.ForeignKey("products_raw.id", ondelete="CASCADE"), nullable=False),
        sa.Column("similarity_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("image_similarity_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_product_duplicate_matches_cluster_key", "product_duplicate_matches", ["cluster_key"], unique=False)

    op.create_table(
        "product_score_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("product_id", sa.Integer(), sa.ForeignKey("products_scored.id", ondelete="CASCADE"), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("winning_score", sa.Float(), nullable=False),
        sa.Column("score_popularity", sa.Float(), nullable=False),
        sa.Column("score_social", sa.Float(), nullable=False),
        sa.Column("score_trend", sa.Float(), nullable=False),
        sa.Column("score_price", sa.Float(), nullable=False),
        sa.Column("score_unicity", sa.Float(), nullable=False),
        sa.Column("trend_30d", sa.Float(), nullable=False, server_default="0"),
        sa.Column("category_normalized", sa.String(length=100), nullable=False),
        sa.Column("price_mad", sa.Numeric(12, 2), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_product_score_history_product_id", "product_score_history", ["product_id"], unique=False)
    op.create_index("ix_product_score_history_snapshot_date", "product_score_history", ["snapshot_date"], unique=False)
    op.create_index("ix_product_score_history_category_normalized", "product_score_history", ["category_normalized"], unique=False)

    op.create_table(
        "etl_runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("job_name", sa.String(length=120), nullable=False),
        sa.Column("status", job_status, nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("processed_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("inserted_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("updated_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("invalid_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("metadata_json", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
    )
    op.create_index("ix_etl_runs_job_name", "etl_runs", ["job_name"], unique=False)

    op.create_table(
        "trend_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("metric_type", sa.String(length=80), nullable=False),
        sa.Column("subject_type", sa.String(length=80), nullable=False),
        sa.Column("subject_value", sa.String(length=255), nullable=False),
        sa.Column("window", sa.String(length=10), nullable=False),
        sa.Column("growth_rate", sa.Float(), nullable=False),
        sa.Column("momentum_score", sa.Float(), nullable=False, server_default="0"),
        sa.Column("data", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("computed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_trend_snapshots_metric_type", "trend_snapshots", ["metric_type"], unique=False)
    op.create_index("ix_trend_snapshots_subject_type", "trend_snapshots", ["subject_type"], unique=False)
    op.create_index("ix_trend_snapshots_subject_value", "trend_snapshots", ["subject_value"], unique=False)
    op.create_index("ix_trend_snapshots_window", "trend_snapshots", ["window"], unique=False)
    op.create_index("ix_trend_snapshots_computed_at", "trend_snapshots", ["computed_at"], unique=False)

    op.create_table(
        "analytics_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("snapshot_type", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("data", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("computed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("ix_analytics_snapshots_snapshot_type", "analytics_snapshots", ["snapshot_type"], unique=False)
    op.create_index("ix_analytics_snapshots_computed_at", "analytics_snapshots", ["computed_at"], unique=False)

    op.create_table(
        "job_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("job_name", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_job_logs_job_name", "job_logs", ["job_name"], unique=False)
    op.create_index("ix_job_logs_status", "job_logs", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_job_logs_status", table_name="job_logs")
    op.drop_index("ix_job_logs_job_name", table_name="job_logs")
    op.drop_table("job_logs")

    op.drop_index("ix_analytics_snapshots_computed_at", table_name="analytics_snapshots")
    op.drop_index("ix_analytics_snapshots_snapshot_type", table_name="analytics_snapshots")
    op.drop_table("analytics_snapshots")

    op.drop_index("ix_trend_snapshots_computed_at", table_name="trend_snapshots")
    op.drop_index("ix_trend_snapshots_window", table_name="trend_snapshots")
    op.drop_index("ix_trend_snapshots_subject_value", table_name="trend_snapshots")
    op.drop_index("ix_trend_snapshots_subject_type", table_name="trend_snapshots")
    op.drop_index("ix_trend_snapshots_metric_type", table_name="trend_snapshots")
    op.drop_table("trend_snapshots")

    op.drop_index("ix_etl_runs_job_name", table_name="etl_runs")
    op.drop_table("etl_runs")

    op.drop_index("ix_product_score_history_category_normalized", table_name="product_score_history")
    op.drop_index("ix_product_score_history_snapshot_date", table_name="product_score_history")
    op.drop_index("ix_product_score_history_product_id", table_name="product_score_history")
    op.drop_table("product_score_history")

    op.drop_index("ix_product_duplicate_matches_cluster_key", table_name="product_duplicate_matches")
    op.drop_table("product_duplicate_matches")

    op.drop_index("ix_products_scored_computed_at", table_name="products_scored")
    op.drop_index("ix_products_scored_winning_score", table_name="products_scored")
    op.drop_index("ix_products_scored_price_mad", table_name="products_scored")
    op.drop_index("ix_products_scored_category_normalized", table_name="products_scored")
    op.drop_index("ix_products_scored_source_primary", table_name="products_scored")
    op.drop_index("ix_products_scored_cluster_key", table_name="products_scored")
    op.drop_table("products_scored")

    op.drop_index("ix_products_raw_scraped_at", table_name="products_raw")
    op.drop_index("ix_products_raw_price_mad", table_name="products_raw")
    op.drop_index("ix_products_raw_category", table_name="products_raw")
    op.drop_index("ix_products_raw_source", table_name="products_raw")
    op.drop_table("products_raw")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    sa.Enum(name="jobstatus").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="user_role").drop(op.get_bind(), checkfirst=True)

