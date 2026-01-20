namespace FootballPlayers.Api.DTOs.Auth;

/// <summary>
/// Response DTO for authentication token.
/// </summary>
public class TokenResponse
{
    public string AccessToken { get; set; } = string.Empty;
    public string TokenType { get; set; } = "bearer";
}
