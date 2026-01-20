using System.ComponentModel.DataAnnotations;

namespace FootballPlayers.Api.DTOs.Auth;

/// <summary>
/// Request DTO for user login.
/// </summary>
public class LoginRequest
{
    [Required]
    [EmailAddress]
    public string Email { get; set; } = string.Empty;

    [Required]
    public string Password { get; set; } = string.Empty;

    [Required]
    public string Otp { get; set; } = string.Empty; // Stub for MVP
}
