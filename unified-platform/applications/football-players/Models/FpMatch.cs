using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json;
using PlatformCore.Models;

namespace UnifiedPlatform.Applications.FootballPlayers.Models;

/// <summary>
/// Football Players Match model - namespaced as fp_matches.
/// </summary>
public class FpMatch
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    public int CreatorId { get; set; } // References PlatformUser

    public int? VenueId { get; set; }

    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    [Column(TypeName = "jsonb")]
    public string Location { get; set; } = string.Empty;

    [Required]
    public DateTime DateTime { get; set; }

    [Required]
    [Range(2, int.MaxValue)]
    public int RequiredPlayers { get; set; }

    [Required]
    public FpMatchStatus Status { get; set; } = FpMatchStatus.Open;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    [ForeignKey("CreatorId")]
    public PlatformUser Creator { get; set; } = null!;

    [ForeignKey("VenueId")]
    public FpVenue? Venue { get; set; }

    public ICollection<FpMatchPlayer> Players { get; set; } = new List<FpMatchPlayer>();
    public ICollection<FpRating> Ratings { get; set; } = new List<FpRating>();

    public (double Lat, double Lng) GetLocation()
    {
        var location = JsonSerializer.Deserialize<Dictionary<string, double>>(Location);
        return (location?["lat"] ?? 0, location?["lng"] ?? 0);
    }

    public void SetLocation(double lat, double lng)
    {
        Location = JsonSerializer.Serialize(new { lat, lng });
    }
}

public enum FpMatchStatus
{
    Open,
    Full,
    Completed
}
