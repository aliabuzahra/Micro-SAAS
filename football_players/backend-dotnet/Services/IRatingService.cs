using FootballPlayers.Api.DTOs.Rating;
using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Interface for rating service operations.
/// </summary>
public interface IRatingService
{
    Task<Rating> CreateRatingAsync(RatingCreateDto dto, int fromUserId, int tenantId);
    Task<List<Rating>> GetUserRatingsAsync(int userId, int tenantId);
    Task<RatingResponseDto> ToResponseDtoAsync(Rating rating, int tenantId);
}
