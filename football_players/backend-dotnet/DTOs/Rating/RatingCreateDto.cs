using System.ComponentModel.DataAnnotations;

namespace FootballPlayers.Api.DTOs.Rating;

/// <summary>
/// Request DTO for creating a rating.
/// </summary>
public class RatingCreateDto
{
    [Required]
    public int MatchId { get; set; }

    [Required]
    public int ToUserId { get; set; }

    [Required]
    [Range(1, 5, ErrorMessage = "Stars must be between 1 and 5")]
    public int Stars { get; set; }
}
