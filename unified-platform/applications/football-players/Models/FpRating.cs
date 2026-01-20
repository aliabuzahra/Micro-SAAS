using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using PlatformCore.Models;

namespace UnifiedPlatform.Applications.FootballPlayers.Models;

/// <summary>
/// Football Players Rating model - namespaced as fp_ratings.
/// </summary>
public class FpRating
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    public int MatchId { get; set; }

    [Required]
    public int FromUserId { get; set; } // References PlatformUser

    [Required]
    public int ToUserId { get; set; } // References PlatformUser

    [Required]
    [Range(1, 5)]
    public int Stars { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    [ForeignKey("MatchId")]
    public FpMatch Match { get; set; } = null!;

    [ForeignKey("FromUserId")]
    public PlatformUser FromUser { get; set; } = null!;

    [ForeignKey("ToUserId")]
    public PlatformUser ToUser { get; set; } = null!;
}
