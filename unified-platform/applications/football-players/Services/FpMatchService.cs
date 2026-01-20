using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Models;
using PlatformCore.Services;
using UnifiedPlatform.Applications.FootballPlayers.Models;
using UnifiedPlatform.Applications.FootballPlayers.DTOs;

namespace UnifiedPlatform.Applications.FootballPlayers.Services;

/// <summary>
/// Football Players Match Service - integrated with platform core.
/// </summary>
public class FpMatchService
{
    private readonly PlatformDbContext _context;
    private readonly ISubscriptionService _subscriptionService;
    private readonly IUsageTrackingService _usageService;

    public FpMatchService(
        PlatformDbContext context,
        ISubscriptionService subscriptionService,
        IUsageTrackingService usageService)
    {
        _context = context;
        _subscriptionService = subscriptionService;
        _usageService = usageService;
    }

    /// <summary>
    /// Create a new match (with subscription and usage tracking).
    /// </summary>
    public async Task<FpMatch> CreateMatchAsync(FpMatchCreateDto dto, int creatorId, int tenantId)
    {
        // Check subscription limits
        var currentMatches = await _context.FpMatches
            .CountAsync(m => m.TenantId == tenantId && 
                           m.CreatedAt >= DateTime.UtcNow.AddMonths(-1));

        var canCreate = await _subscriptionService.CheckPlanLimitAsync(
            tenantId, "matches_per_month", currentMatches);

        if (!canCreate)
        {
            throw new InvalidOperationException("Plan limit exceeded: matches_per_month");
        }

        // Validate venue if provided
        if (dto.VenueId.HasValue)
        {
            var venue = await _context.FpVenues
                .FirstOrDefaultAsync(v => v.Id == dto.VenueId.Value && v.TenantId == tenantId);

            if (venue == null)
            {
                throw new KeyNotFoundException("Venue not found");
            }
        }

        // Create match
        var match = new FpMatch
        {
            TenantId = tenantId,
            CreatorId = creatorId,
            VenueId = dto.VenueId,
            City = dto.City,
            DateTime = dto.DateTime,
            RequiredPlayers = dto.RequiredPlayers,
            Status = FpMatchStatus.Open,
            CreatedAt = DateTime.UtcNow
        };
        match.SetLocation(dto.Location.Lat, dto.Location.Lng);

        _context.FpMatches.Add(match);
        await _context.SaveChangesAsync();

        // Add creator as first player
        var matchPlayer = new FpMatchPlayer
        {
            MatchId = match.Id,
            UserId = creatorId,
            JoinedAt = DateTime.UtcNow
        };
        _context.FpMatchPlayers.Add(matchPlayer);
        await _context.SaveChangesAsync();

        // Track usage
        await _usageService.TrackUsageAsync(
            tenantId, "football_players", "match_creation", 1);

        return match;
    }

    /// <summary>
    /// Get match by ID (within tenant).
    /// </summary>
    public async Task<FpMatch?> GetMatchByIdAsync(int matchId, int tenantId)
    {
        return await _context.FpMatches
            .Include(m => m.Creator)
            .Include(m => m.Venue)
            .Include(m => m.Players)
                .ThenInclude(mp => mp.User)
            .FirstOrDefaultAsync(m => m.Id == matchId && m.TenantId == tenantId);
    }

    /// <summary>
    /// List matches (within tenant).
    /// </summary>
    public async Task<List<FpMatch>> ListMatchesAsync(int tenantId, string? city = null)
    {
        var query = _context.FpMatches
            .Where(m => m.TenantId == tenantId);

        if (!string.IsNullOrEmpty(city))
        {
            query = query.Where(m => m.City.Contains(city));
        }

        return await query
            .OrderBy(m => m.DateTime)
            .ToListAsync();
    }
}
