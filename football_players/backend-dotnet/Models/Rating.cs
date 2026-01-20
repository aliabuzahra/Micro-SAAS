using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace FootballPlayers.Api.Models;

/// <summary>
/// Rating model representing a user's rating of another user after a match.
/// Ratings belong to a tenant and are isolated by tenant_id.
/// </summary>
public class Rating
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    public int MatchId { get; set; }

    [Required]
    public int FromUserId { get; set; }

    [Required]
    public int ToUserId { get; set; }

    [Required]
    [Range(1, 5)]
    public int Stars { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    [ForeignKey("MatchId")]
    public Match Match { get; set; } = null!;

    [ForeignKey("FromUserId")]
    public User FromUser { get; set; } = null!;

    [ForeignKey("ToUserId")]
    public User ToUser { get; set; } = null!;
}
