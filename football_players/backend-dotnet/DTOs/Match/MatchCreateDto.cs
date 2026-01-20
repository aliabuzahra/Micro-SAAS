using System.ComponentModel.DataAnnotations;

namespace FootballPlayers.Api.DTOs.Match;

/// <summary>
/// Request DTO for creating a match.
/// </summary>
public class MatchCreateDto
{
    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    public LocationDto Location { get; set; } = new();

    [Required]
    public DateTime DateTime { get; set; }

    [Required]
    [Range(2, int.MaxValue, ErrorMessage = "Must be at least 2 players")]
    public int RequiredPlayers { get; set; }

    public int? VenueId { get; set; }
}
