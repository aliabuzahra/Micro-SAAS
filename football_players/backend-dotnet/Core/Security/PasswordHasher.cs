using BCrypt.Net;

namespace FootballPlayers.Api.Core.Security;

/// <summary>
/// Service for password hashing and verification.
/// </summary>
public static class PasswordHasher
{
    /// <summary>
    /// Hash a password using BCrypt.
    /// </summary>
    public static string HashPassword(string password)
    {
        return BCrypt.Net.BCrypt.HashPassword(password);
    }

    /// <summary>
    /// Verify a password against a hash.
    /// </summary>
    public static bool VerifyPassword(string password, string hash)
    {
        return BCrypt.Net.BCrypt.Verify(password, hash);
    }
}
