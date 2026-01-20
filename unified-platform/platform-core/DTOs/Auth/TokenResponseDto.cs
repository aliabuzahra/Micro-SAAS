namespace PlatformCore.DTOs.Auth;

/// <summary>
/// Response DTO for authentication token.
/// </summary>
public class TokenResponseDto
{
    public string AccessToken { get; set; } = string.Empty;
    public string TokenType { get; set; } = "bearer";
    public int TenantId { get; set; }
    public int UserId { get; set; }
}
