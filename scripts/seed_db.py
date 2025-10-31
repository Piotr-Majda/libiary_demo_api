#!/usr/bin/env python3
"""Standalone script to seed the database.

Usage:
    python scripts/seed_db.py
    or
    uv run python scripts/seed_db.py
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.db.session import SessionLocal  # noqa: E402
from app.db.seeds import seed_database  # noqa: E402


def main():
    """Run database seeding."""
    print("Starting database seed...")

    session = SessionLocal()
    try:
        result = seed_database(session)
        print("✓ Seeding completed successfully!")
        print(f"  - Borrowers: {result['total_borrowers']} total")
        print(f"  - Books: {result['total_books']} total")
    except Exception as e:
        session.rollback()
        print(f"✗ Seeding failed: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        session.close()


if __name__ == "__main__":
    main()
