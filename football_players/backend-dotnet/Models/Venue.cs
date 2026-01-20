using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json;

namespace FootballPlayers.Api.Models;

/// <summary>
/// Venue model representing a football venue.
/// Venues belong to a tenant and are isolated by tenant_id.
/// </summary>
public class Venue
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;

    [Required]
    [MaxLength(255)]
    public string City { get; set; } = string.Empty;

    [Required]
    [Column(TypeName = "jsonb")]
    public string Location { get; set; } = string.Empty; // JSON: {"lat": float, "lng": float}

    [Required]
    public bool IsActive { get; set; } = true;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    public ICollection<Match> Matches { get; set; } = new List<Match>();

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
