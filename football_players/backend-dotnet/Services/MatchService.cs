using Microsoft.EntityFrameworkCore;
using FootballPlayers.Api.Data;
using FootballPlayers.Api.Models;
using FootballPlayers.Api.DTOs.Match;
using System.Text.Json;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Service for match-related business logic.
/// </summary>
public class MatchService : IMatchService
{
    private readonly ApplicationDbContext _context;

    public MatchService(ApplicationDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Create a new match.
    /// </summary>
    public async Task<Match> CreateMatchAsync(MatchCreateDto dto, int creatorId, int tenantId)
    {
        // Validate venue if provided (within tenant)
        if (dto.VenueId.HasValue)
        {
            var venue = await _context.Venues
                .FirstOrDefaultAsync(v => v.Id == dto.VenueId.Value && v.TenantId == tenantId);

            if (venue == null)
            {
                throw new KeyNotFoundException("Venue not found");
            }
        }

        // Create match
        var match = new Match
        {
            TenantId = tenantId,
            CreatorId = creatorId,
            VenueId = dto.VenueId,
            City = dto.City,
            DateTime = dto.DateTime,
            RequiredPlayers = dto.RequiredPlayers,
            Status = MatchStatus.Open,
            CreatedAt = DateTime.UtcNow
        };
        match.SetLocation(dto.Location.Lat, dto.Location.Lng);

        _context.Matches.Add(match);
        await _context.SaveChangesAsync();

        // Add creator as first player
        var matchPlayer = new MatchPlayer
        {
            MatchId = match.Id,
            UserId = creatorId,
            JoinedAt = DateTime.UtcNow
        };
        _context.MatchPlayers.Add(matchPlayer);
        await _context.SaveChangesAsync();

        return match;
    }

    /// <summary>
    /// Get match by ID (within tenant).
    /// </summary>
    public async Task<Match?> GetMatchByIdAsync(int matchId, int tenantId)
    {
        return await _context.Matches
            .Include(m => m.Creator)
            .Include(m => m.Venue)
            .Include(m => m.Players)
                .ThenInclude(mp => mp.User)
            .FirstOrDefaultAsync(m => m.Id == matchId && m.TenantId == tenantId);
    }

    /// <summary>
    /// List matches (within tenant), optionally filtered by city.
    /// </summary>
    public async Task<List<Match>> ListMatchesAsync(int tenantId, string? city = null)
    {
        var query = _context.Matches
            .Where(m => m.TenantId == tenantId);

        if (!string.IsNullOrEmpty(city))
        {
            query = query.Where(m => m.City.Contains(city));
        }

        return await query
            .OrderBy(m => m.DateTime)
            .ToListAsync();
    }

    /// <summary>
    /// Join a match (within tenant).
    /// </summary>
    public async Task<MatchPlayer> JoinMatchAsync(int matchId, int userId, int tenantId)
    {
        var match = await GetMatchByIdAsync(matchId, tenantId);
        if (match == null)
        {
            throw new KeyNotFoundException("Match not found");
        }

        if (match.Status != MatchStatus.Open)
        {
            throw new InvalidOperationException("Match is not open for joining");
        }

        // Check if already joined
        var existing = await _context.MatchPlayers
            .FirstOrDefaultAsync(mp => mp.MatchId == matchId && mp.UserId == userId);

        if (existing != null)
        {
            throw new InvalidOperationException("Already joined this match");
        }

        // Check if match is full
        var currentPlayers = await _context.MatchPlayers
            .CountAsync(mp => mp.MatchId == matchId);

        if (currentPlayers >= match.RequiredPlayers)
        {
            match.Status = MatchStatus.Full;
            await _context.SaveChangesAsync();
            throw new InvalidOperationException("Match is already full");
        }

        // Join match
        var matchPlayer = new MatchPlayer
        {
            MatchId = matchId,
            UserId = userId,
            JoinedAt = DateTime.UtcNow
        };
        _context.MatchPlayers.Add(matchPlayer);

        // Check if now full
        var newCount = currentPlayers + 1;
        if (newCount >= match.RequiredPlayers)
        {
            match.Status = MatchStatus.Full;
        }

        await _context.SaveChangesAsync();
        return matchPlayer;
    }

    /// <summary>
    /// Mark match as completed (within tenant).
    /// </summary>
    public async Task<Match> CompleteMatchAsync(int matchId, int creatorId, int tenantId)
    {
        var match = await GetMatchByIdAsync(matchId, tenantId);
        if (match == null)
        {
            throw new KeyNotFoundException("Match not found");
        }

        // Only creator can complete
        if (match.CreatorId != creatorId)
        {
            throw new UnauthorizedAccessException("Only match creator can complete the match");
        }

        if (match.Status == MatchStatus.Completed)
        {
            throw new InvalidOperationException("Match is already completed");
        }

        match.Status = MatchStatus.Completed;
        await _context.SaveChangesAsync();

        return match;
    }

    /// <summary>
    /// Convert Match model to MatchResponseDto.
    /// </summary>
    public async Task<MatchResponseDto> ToResponseDtoAsync(Match match, int tenantId)
    {
        // Ensure match is loaded with related data
        var loadedMatch = await _context.Matches
            .Include(m => m.Creator)
            .Include(m => m.Venue)
            .Include(m => m.Players)
                .ThenInclude(mp => mp.User)
            .FirstOrDefaultAsync(m => m.Id == match.Id && m.TenantId == tenantId);

        if (loadedMatch == null)
        {
            throw new KeyNotFoundException("Match not found");
        }

        var location = loadedMatch.GetLocation();

        return new MatchResponseDto
        {
            Id = loadedMatch.Id,
            CreatorId = loadedMatch.CreatorId,
            CreatorName = loadedMatch.Creator?.Name ?? string.Empty,
            VenueId = loadedMatch.VenueId,
            VenueName = loadedMatch.Venue?.Name,
            City = loadedMatch.City,
            Location = new LocationDto { Lat = location.Lat, Lng = location.Lng },
            DateTime = loadedMatch.DateTime,
            RequiredPlayers = loadedMatch.RequiredPlayers,
            Status = loadedMatch.Status,
            CurrentPlayers = loadedMatch.Players.Count,
            Players = loadedMatch.Players.Select(mp => new MatchPlayerInfoDto
            {
                UserId = mp.UserId,
                Name = mp.User?.Name ?? string.Empty,
                JoinedAt = mp.JoinedAt
            }).ToList(),
            CreatedAt = loadedMatch.CreatedAt
        };
    }
}
