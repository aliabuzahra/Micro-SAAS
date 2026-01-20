using System.ComponentModel.DataAnnotations;

namespace PlatformCore.DTOs.Auth;

/// <summary>
/// Request DTO for user login.
/// </summary>
public class LoginRequestDto
{
    [Required]
    [EmailAddress]
    public string Email { get; set; } = string.Empty;

    [Required]
    public string Password { get; set; } = string.Empty;

    [Required]
    public int TenantId { get; set; }
}
