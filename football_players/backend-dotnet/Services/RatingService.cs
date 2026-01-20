using Microsoft.EntityFrameworkCore;
using FootballPlayers.Api.Data;
using FootballPlayers.Api.Models;
using FootballPlayers.Api.DTOs.Rating;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Service for rating-related business logic.
/// </summary>
public class RatingService : IRatingService
{
    private readonly ApplicationDbContext _context;

    public RatingService(ApplicationDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Create a new rating.
    /// </summary>
    public async Task<Rating> CreateRatingAsync(RatingCreateDto dto, int fromUserId, int tenantId)
    {
        // Validate match exists (within tenant)
        var match = await _context.Matches
            .FirstOrDefaultAsync(m => m.Id == dto.MatchId && m.TenantId == tenantId);

        if (match == null)
        {
            throw new KeyNotFoundException("Match not found");
        }

        // Check match status is COMPLETED
        if (match.Status != MatchStatus.Completed)
        {
            throw new InvalidOperationException("Can only rate players after match is completed");
        }

        // Check both users joined the match
        var fromUserJoined = await _context.MatchPlayers
            .AnyAsync(mp => mp.MatchId == dto.MatchId && mp.UserId == fromUserId);

        var toUserJoined = await _context.MatchPlayers
            .AnyAsync(mp => mp.MatchId == dto.MatchId && mp.UserId == dto.ToUserId);

        if (!fromUserJoined || !toUserJoined)
        {
            throw new InvalidOperationException("Both users must have joined the match");
        }

        // Prevent self-rating
        if (fromUserId == dto.ToUserId)
        {
            throw new InvalidOperationException("Cannot rate yourself");
        }

        // Check for duplicate rating
        var existing = await _context.Ratings
            .FirstOrDefaultAsync(r =>
                r.MatchId == dto.MatchId &&
                r.FromUserId == fromUserId &&
                r.ToUserId == dto.ToUserId &&
                r.TenantId == tenantId);

        if (existing != null)
        {
            throw new InvalidOperationException("Already rated this player for this match");
        }

        // Validate stars
        if (dto.Stars < 1 || dto.Stars > 5)
        {
            throw new ArgumentException("Stars must be between 1 and 5");
        }

        // Create rating
        var rating = new Rating
        {
            TenantId = tenantId,
            MatchId = dto.MatchId,
            FromUserId = fromUserId,
            ToUserId = dto.ToUserId,
            Stars = dto.Stars,
            CreatedAt = DateTime.UtcNow
        };

        _context.Ratings.Add(rating);
        await _context.SaveChangesAsync();

        // Update average rating for to_user
        await UpdateUserRatingAsync(dto.ToUserId, tenantId);

        return rating;
    }

    /// <summary>
    /// Get all ratings for a user (within tenant).
    /// </summary>
    public async Task<List<Rating>> GetUserRatingsAsync(int userId, int tenantId)
    {
        return await _context.Ratings
            .Where(r => r.ToUserId == userId && r.TenantId == tenantId)
            .OrderByDescending(r => r.CreatedAt)
            .ToListAsync();
    }

    /// <summary>
    /// Convert Rating model to RatingResponseDto.
    /// </summary>
    public async Task<RatingResponseDto> ToResponseDtoAsync(Rating rating, int tenantId)
    {
        var loadedRating = await _context.Ratings
            .Include(r => r.FromUser)
            .Include(r => r.ToUser)
            .FirstOrDefaultAsync(r => r.Id == rating.Id && r.TenantId == tenantId);

        if (loadedRating == null)
        {
            throw new KeyNotFoundException("Rating not found");
        }

        return new RatingResponseDto
        {
            Id = loadedRating.Id,
            MatchId = loadedRating.MatchId,
            FromUserId = loadedRating.FromUserId,
            FromUserName = loadedRating.FromUser?.Name ?? string.Empty,
            ToUserId = loadedRating.ToUserId,
            ToUserName = loadedRating.ToUser?.Name ?? string.Empty,
            Stars = loadedRating.Stars,
            CreatedAt = loadedRating.CreatedAt
        };
    }

    /// <summary>
    /// Update user's average rating and matches count.
    /// </summary>
    private async Task UpdateUserRatingAsync(int userId, int tenantId)
    {
        var user = await _context.Users
            .FirstOrDefaultAsync(u => u.Id == userId && u.TenantId == tenantId);

        if (user == null)
        {
            return;
        }

        // Get all ratings for this user (within tenant)
        var ratings = await _context.Ratings
            .Where(r => r.ToUserId == userId && r.TenantId == tenantId)
            .ToListAsync();

        if (ratings.Any())
        {
            user.AvgRating = (decimal)ratings.Average(r => r.Stars);
        }
        else
        {
            user.AvgRating = 0;
        }

        // Update matches count
        user.MatchesCount = await _context.MatchPlayers
            .CountAsync(mp => mp.UserId == userId);

        await _context.SaveChangesAsync();
    }
}
