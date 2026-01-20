using System.ComponentModel.DataAnnotations;
using FootballPlayers.Api.DTOs.Match;

namespace FootballPlayers.Api.DTOs.Venue;

/// <summary>
/// Request DTO for creating a venue.
/// </summary>
public class VenueCreateDto
{
    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;

    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    public LocationDto Location { get; set; } = new();
}
