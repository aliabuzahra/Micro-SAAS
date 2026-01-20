using System.ComponentModel.DataAnnotations;

namespace UnifiedPlatform.Applications.FootballPlayers.DTOs;

public class LocationDto
{
    public double Lat { get; set; }
    public double Lng { get; set; }
}

public class FpMatchCreateDto
{
    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    public LocationDto Location { get; set; } = new();

    [Required]
    public DateTime DateTime { get; set; }

    [Required]
    [Range(2, int.MaxValue)]
    public int RequiredPlayers { get; set; }

    public int? VenueId { get; set; }
}
