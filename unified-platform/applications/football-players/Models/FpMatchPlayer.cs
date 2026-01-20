using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using PlatformCore.Models;

namespace UnifiedPlatform.Applications.FootballPlayers.Models;

/// <summary>
/// Football Players MatchPlayer model - namespaced as fp_match_players.
/// </summary>
public class FpMatchPlayer
{
    [Key]
    [Column(Order = 0)]
    public int MatchId { get; set; }

    [Key]
    [Column(Order = 1)]
    public int UserId { get; set; } // References PlatformUser

    [Required]
    public DateTime JoinedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("MatchId")]
    public FpMatch Match { get; set; } = null!;

    [ForeignKey("UserId")]
    public PlatformUser User { get; set; } = null!;
}
