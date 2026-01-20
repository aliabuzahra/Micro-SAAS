using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json;
using PlatformCore.Models;

namespace UnifiedPlatform.Applications.FootballPlayers.Models;

/// <summary>
/// Football Players Venue model - namespaced as fp_venues.
/// </summary>
public class FpVenue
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
    public string Location { get; set; } = string.Empty;

    [Required]
    public bool IsActive { get; set; } = true;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    public ICollection<FpMatch> Matches { get; set; } = new List<FpMatch>();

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
