namespace FootballPlayers.Api.DTOs.Venue;

/// <summary>
/// Response DTO for venue statistics.
/// </summary>
public class VenueStatsDto
{
    public int VenueId { get; set; }
    public string VenueName { get; set; } = string.Empty;
    public int TotalMatches { get; set; }
    public int TotalPlayers { get; set; }
    public List<PeakTimeDto> PeakTimes { get; set; } = new();
}

/// <summary>
/// DTO for peak time information.
/// </summary>
public class PeakTimeDto
{
    public int Hour { get; set; }
    public int Count { get; set; }
}
