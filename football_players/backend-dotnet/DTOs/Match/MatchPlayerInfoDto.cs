namespace FootballPlayers.Api.DTOs.Match;

/// <summary>
/// DTO for match player information.
/// </summary>
public class MatchPlayerInfoDto
{
    public int UserId { get; set; }
    public string Name { get; set; } = string.Empty;
    public DateTime JoinedAt { get; set; }
}
