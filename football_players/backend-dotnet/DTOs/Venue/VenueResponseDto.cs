using FootballPlayers.Api.DTOs.Match;

namespace FootballPlayers.Api.DTOs.Venue;

/// <summary>
/// Response DTO for venue information.
/// </summary>
public class VenueResponseDto
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string City { get; set; } = string.Empty;
    public LocationDto Location { get; set; } = new();
    public bool IsActive { get; set; }
}
