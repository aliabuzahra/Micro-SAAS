using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.DTOs.Match;

/// <summary>
/// Response DTO for match information.
/// </summary>
public class MatchResponseDto
{
    public int Id { get; set; }
    public int CreatorId { get; set; }
    public string CreatorName { get; set; } = string.Empty;
    public int? VenueId { get; set; }
    public string? VenueName { get; set; }
    public string City { get; set; } = string.Empty;
    public LocationDto Location { get; set; } = new();
    public DateTime DateTime { get; set; }
    public int RequiredPlayers { get; set; }
    public MatchStatus Status { get; set; }
    public int CurrentPlayers { get; set; }
    public List<MatchPlayerInfoDto> Players { get; set; } = new();
    public DateTime CreatedAt { get; set; }
}
