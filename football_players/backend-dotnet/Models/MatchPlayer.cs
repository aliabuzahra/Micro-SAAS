using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace FootballPlayers.Api.Models;

/// <summary>
/// MatchPlayer model representing a user's participation in a match.
/// </summary>
public class MatchPlayer
{
    [Key]
    [Column(Order = 0)]
    public int MatchId { get; set; }

    [Key]
    [Column(Order = 1)]
    public int UserId { get; set; }

    [Required]
    public DateTime JoinedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("MatchId")]
    public Match Match { get; set; } = null!;

    [ForeignKey("UserId")]
    public User User { get; set; } = null!;
}
