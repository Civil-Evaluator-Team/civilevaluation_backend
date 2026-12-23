import os
import sqlite3
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_legacy_sqlite_database_upgrades_to_current_head(tmp_path):
    database_path = tmp_path / "legacy.db"
    connection = sqlite3.connect(database_path)
    connection.execute(
        """
        CREATE TABLE users (
            id INTEGER NOT NULL PRIMARY KEY,
            full_name VARCHAR(150) NOT NULL,
            email VARCHAR(255) NOT NULL,
            hashed_password VARCHAR(255) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    # The pre-tenant ORM model indexed both its primary key and email column.
    connection.execute("CREATE INDEX ix_users_id ON users (id)")
    connection.execute("CREATE UNIQUE INDEX ix_users_email ON users (email)")
    connection.execute(
        "INSERT INTO users (id, full_name, email, hashed_password) VALUES (1, ?, ?, ?)",
        ("Legacy Engineer", "legacy@example.com", "legacy-hash"),
    )
    connection.commit()
    connection.close()

    environment = os.environ.copy()
    environment["DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"
    baseline = subprocess.run(
        [sys.executable, "-m", "alembic", "stamp", "0000_initial_users"],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert baseline.returncode == 0, baseline.stdout + baseline.stderr
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    connection = sqlite3.connect(database_path)
    try:
        user = connection.execute(
            "SELECT full_name, email, hashed_password FROM users WHERE id = 1"
        ).fetchone()
        revision = connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()[0]
        report_template_columns = {
            row[1]: row for row in connection.execute("PRAGMA table_info(report_templates)")
        }
        user_columns = {row[1]: row for row in connection.execute("PRAGMA table_info(users)")}
        organization_columns = {
            row[1]: row for row in connection.execute("PRAGMA table_info(organizations)")
        }
        rate_analysis_columns = {
            row[1]: row for row in connection.execute("PRAGMA table_info(rate_analyses)")
        }
        user_indexes = {
            row[1] for row in connection.execute("PRAGMA index_list(users)")
        }
    finally:
        connection.close()

    assert user == ("Legacy Engineer", "legacy@example.com", "legacy-hash")
    assert revision == "0011_rate_analyses"
    # Match the ORM schema: these are Python-side defaults, not DB defaults.
    assert report_template_columns["configuration"][4] is None
    assert rate_analysis_columns["overhead_percent"][4] is None
    # Timestamp columns use the same database-side defaults as create_all.
    assert user_columns["created_at"][4] == "CURRENT_TIMESTAMP"
    assert user_columns["updated_at"][4] == "CURRENT_TIMESTAMP"
    assert organization_columns["updated_at"][4] == "CURRENT_TIMESTAMP"
    assert {"ix_users_id", "ix_users_email", "ix_users_firebase_uid"}.issubset(user_indexes)

    downgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "downgrade", "0000_initial_users"],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert downgrade.returncode == 0, downgrade.stdout + downgrade.stderr
    connection = sqlite3.connect(database_path)
    try:
        restored_user = connection.execute(
            "SELECT full_name, email, hashed_password FROM users WHERE id = 1"
        ).fetchone()
        restored_columns = {
            row[1]: row for row in connection.execute("PRAGMA table_info(users)")
        }
        remaining_tables = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        remaining_revision = connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()[0]
    finally:
        connection.close()

    assert restored_user == ("Legacy Engineer", "legacy@example.com", "legacy-hash")
    assert set(restored_columns) == {"id", "full_name", "email", "hashed_password", "created_at"}
    assert restored_columns["hashed_password"][3] == 1
    assert "organizations" not in remaining_tables
    assert remaining_revision == "0000_initial_users"


def test_empty_sqlite_database_can_upgrade_from_zero_to_head(tmp_path):
    database_path = tmp_path / "fresh.db"
    environment = os.environ.copy()
    environment["DATABASE_URL"] = f"sqlite:///{database_path.as_posix()}"
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=PROJECT_ROOT,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    connection = sqlite3.connect(database_path)
    try:
        tables = {
            row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        revision = connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()[0]
    finally:
        connection.close()

    assert revision == "0011_rate_analyses"
    assert {"users", "organizations", "projects", "properties", "rate_analyses", "reports"}.issubset(tables)