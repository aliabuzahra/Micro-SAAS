using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json;

namespace FootballPlayers.Api.Models;

/// <summary>
/// Match model representing a football match.
/// Matches belong to a tenant and are isolated by tenant_id.
/// </summary>
public class Match
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    public int CreatorId { get; set; }

    public int? VenueId { get; set; }

    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    [Column(TypeName = "jsonb")]
    public string Location { get; set; } = string.Empty; // JSON: {"lat": float, "lng": float}

    [Required]
    public DateTime DateTime { get; set; }

    [Required]
    [Range(2, int.MaxValue)]
    public int RequiredPlayers { get; set; }

    [Required]
    public MatchStatus Status { get; set; } = MatchStatus.Open;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    [ForeignKey("CreatorId")]
    public User Creator { get; set; } = null!;

    [ForeignKey("VenueId")]
    public Venue? Venue { get; set; }

    public ICollection<MatchPlayer> Players { get; set; } = new List<MatchPlayer>();
    public ICollection<Rating> Ratings { get; set; } = new List<Rating>();

    /// <summary>
    /// Parse location JSON to get latitude and longitude.
    /// </summary>
    public (double Lat, double Lng) GetLocation()
    {
        var location = JsonSerializer.Deserialize<Dictionary<string, double>>(Location);
        return (location?["lat"] ?? 0, location?["lng"] ?? 0);
    }

    /// <summary>
    /// Set location from latitude and longitude.
    /// </summary>
    public void SetLocation(double lat, double lng)
    {
        Location = JsonSerializer.Serialize(new { lat, lng });
    }
}
