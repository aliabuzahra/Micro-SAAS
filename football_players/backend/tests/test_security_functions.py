"""
Test cases for security utility functions
Tests: password hashing, JWT token creation/validation, OTP
"""
import pytest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    generate_otp,
    verify_otp
)
from datetime import timedelta


class TestPasswordSecurity:
    """Test password hashing and verification"""
    
    def test_get_password_hash_creates_hash(self):
        """
        ✅ Test password hashing creates non-empty hash
        Arrange: Plain password
        Act: get_password_hash()
        Assert: Non-empty hash returned
        """
        password = "testpassword123"
        hash_result = get_password_hash(password)
        
        assert hash_result is not None
        assert len(hash_result) > 0
        assert hash_result != password  # Should be hashed
    
    def test_verify_password_with_correct_password(self):
        """
        ✅ Test password verification with correct password
        Arrange: Hashed password
        Act: verify_password() with correct password
        Assert: Returns True
        """
        password = "testpassword123"
        hash_result = get_password_hash(password)
        
        assert verify_password(password, hash_result) is True
    
    def test_verify_password_with_incorrect_password(self):
        """
        ❌ Test password verification with incorrect password
        Arrange: Hashed password
        Act: verify_password() with wrong password
        Assert: Returns False
        """
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hash_result = get_password_hash(password)
        
        assert verify_password(wrong_password, hash_result) is False


class TestJWTToken:
    """Test JWT token creation and validation"""
    
    def test_create_access_token_success(self):
        """
        ✅ Test JWT token creation
        Arrange: User data
        Act: create_access_token()
        Assert: Token string returned
        """
        data = {"sub": "1", "email": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_access_token_with_expiry(self):
        """
        ✅ Test JWT token with custom expiry
        Arrange: User data and expiry delta
        Act: create_access_token() with expiry
        Assert: Token created successfully
        """
        data = {"sub": "1", "email": "test@example.com"}
        expires_delta = timedelta(minutes=60)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        assert len(token) > 0
    
    def test_decode_access_token_success(self):
        """
        ✅ Test JWT token decoding
        Arrange: Valid token
        Act: decode_access_token()
        Assert: Payload decoded correctly
        """
        data = {"sub": "1", "email": "test@example.com"}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == "1"
        assert decoded["email"] == "test@example.com"
    
    def test_decode_access_token_invalid(self):
        """
        ❌ Test JWT token decoding with invalid token
        Arrange: Invalid token string
        Act: decode_access_token()
        Assert: Returns None
        """
        invalid_token = "invalid.token.here"
        decoded = decode_access_token(invalid_token)
        
        assert decoded is None


class TestOTP:
    """Test OTP generation and verification (stub)"""
    
    def test_generate_otp_returns_string(self):
        """
        ✅ Test OTP generation returns string
        Arrange: None
        Act: generate_otp()
        Assert: 6-digit string returned
        """
        otp = generate_otp()
        
        assert isinstance(otp, str)
        assert len(otp) == 6
    
    def test_verify_otp_with_valid_otp(self):
        """
        ✅ Test OTP verification with valid OTP
        Arrange: 6-digit OTP
        Act: verify_otp()
        Assert: Returns True
        """
        otp = "123456"
        assert verify_otp(otp) is True
    
    def test_verify_otp_with_invalid_otp(self):
        """
        ❌ Test OTP verification with invalid OTP
        Arrange: Invalid OTP (wrong length or format)
        Act: verify_otp()
        Assert: Returns False
        """
        invalid_otps = ["12345", "1234567", "abcdef", "12345a"]
        
        for invalid_otp in invalid_otps:
            assert verify_otp(invalid_otp) is False

