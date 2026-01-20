"""
Database setup script
Creates tables and optionally seeds data
Run: python setup_db.py [--seed]
"""
import sys
import argparse
from app.core.database import Base, engine

def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully!")

def main():
    parser = argparse.ArgumentParser(description='Setup database')
    parser.add_argument('--seed', action='store_true', help='Seed database with sample data')
    args = parser.parse_args()
    
    create_tables()
    
    if args.seed:
        print("\nSeeding database...")
        from seed_data import *
        print("✅ Database seeded successfully!")

if __name__ == "__main__":
    main()

