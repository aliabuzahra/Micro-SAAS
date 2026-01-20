namespace FootballPlayers.Api.DTOs.Rating;

/// <summary>
/// Response DTO for rating information.
/// </summary>
public class RatingResponseDto
{
    public int Id { get; set; }
    public int MatchId { get; set; }
    public int FromUserId { get; set; }
    public string FromUserName { get; set; } = string.Empty;
    public int ToUserId { get; set; }
    public string ToUserName { get; set; } = string.Empty;
    public int Stars { get; set; }
    public DateTime CreatedAt { get; set; }
}
