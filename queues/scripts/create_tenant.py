#!/usr/bin/env python3
"""
Script to create a new tenant with API key.
Usage: python scripts/create_tenant.py <tenant_name>
"""
import sys
import secrets
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Tenant


def create_tenant(name: str) -> Tenant:
    """Create a new tenant"""
    db: Session = SessionLocal()
    try:
        # Check if tenant already exists
        existing = db.query(Tenant).filter(Tenant.name == name).first()
        if existing:
            print(f"Tenant '{name}' already exists!")
            print(f"API Key: {existing.api_key}")
            return existing
        
        # Generate API key
        api_key = secrets.token_urlsafe(32)
        
        # Create tenant
        tenant = Tenant(name=name, api_key=api_key)
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        
        print(f"Tenant created successfully!")
        print(f"ID: {tenant.id}")
        print(f"Name: {tenant.name}")
        print(f"API Key: {tenant.api_key}")
        print("\n⚠️  Save this API key - it cannot be retrieved later!")
        
        return tenant
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/create_tenant.py <tenant_name>")
        sys.exit(1)
    
    tenant_name = sys.argv[1]
    create_tenant(tenant_name)

