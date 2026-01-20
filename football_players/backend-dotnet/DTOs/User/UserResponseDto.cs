namespace FootballPlayers.Api.DTOs.User;

/// <summary>
/// Response DTO for user information.
/// </summary>
public class UserResponseDto
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public string City { get; set; } = string.Empty;
    public decimal AvgRating { get; set; }
    public int MatchesCount { get; set; }
    public DateTime CreatedAt { get; set; }
}
