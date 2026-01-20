"""
Tests for configuration and settings
"""
import pytest
import os
from unittest.mock import patch
from app.config import Settings


def test_settings_defaults():
    """Test that settings have default values"""
    settings = Settings()
    
    assert settings.app_name == "Queue SaaS"
    assert settings.algorithm == "HS256"
    assert settings.access_token_expire_minutes == 30
    assert settings.debug is False


def test_settings_from_env(monkeypatch):
    """Test that settings can be loaded from environment variables"""
    monkeypatch.setenv("DATABASE_URL", "postgresql://test:test@localhost/test")
    monkeypatch.setenv("REDIS_URL", "redis://test:6379/0")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")
    monkeypatch.setenv("APP_NAME", "Test App")
    monkeypatch.setenv("DEBUG", "True")
    
    settings = Settings()
    
    assert settings.database_url == "postgresql://test:test@localhost/test"
    assert settings.redis_url == "redis://test:6379/0"
    assert settings.secret_key == "test-secret-key"
    assert settings.app_name == "Test App"
    assert settings.debug is True


def test_settings_secret_key_warning(monkeypatch):
    """Test that settings warn about default secret key"""
    monkeypatch.setenv("SECRET_KEY", "your-secret-key-change-in-production")
    monkeypatch.setenv("DEBUG", "False")
    
    import warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        settings = Settings()
        
        # Should warn about default secret key in production
        if not settings.debug:
            assert len(w) > 0
            assert "SECRET_KEY" in str(w[0].message)


def test_settings_workers_config(monkeypatch):
    """Test workers configuration"""
    monkeypatch.setenv("WORKERS", "8")
    
    settings = Settings()
    assert settings.workers == 8


def test_settings_workers_default():
    """Test default workers value"""
    settings = Settings()
    assert settings.workers == 4
