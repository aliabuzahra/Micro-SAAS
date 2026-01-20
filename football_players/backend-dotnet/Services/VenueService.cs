using Microsoft.EntityFrameworkCore;
using FootballPlayers.Api.Data;
using FootballPlayers.Api.Models;
using FootballPlayers.Api.DTOs.Venue;
using FootballPlayers.Api.DTOs.Match;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Service for venue-related business logic.
/// </summary>
public class VenueService : IVenueService
{
    private readonly ApplicationDbContext _context;

    public VenueService(ApplicationDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Create a new venue.
    /// </summary>
    public async Task<Venue> CreateVenueAsync(VenueCreateDto dto, int tenantId)
    {
        var venue = new Venue
        {
            TenantId = tenantId,
            Name = dto.Name,
            City = dto.City,
            IsActive = true
        };
        venue.SetLocation(dto.Location.Lat, dto.Location.Lng);

        _context.Venues.Add(venue);
        await _context.SaveChangesAsync();

        return venue;
    }

    /// <summary>
    /// Get venue by ID (within tenant).
    /// </summary>
    public async Task<Venue?> GetVenueByIdAsync(int venueId, int tenantId)
    {
        return await _context.Venues
            .FirstOrDefaultAsync(v => v.Id == venueId && v.TenantId == tenantId);
    }

    /// <summary>
    /// Convert Venue model to VenueResponseDto.
    /// </summary>
    public async Task<VenueResponseDto> ToResponseDtoAsync(Venue venue)
    {
        var location = venue.GetLocation();

        return new VenueResponseDto
        {
            Id = venue.Id,
            Name = venue.Name,
            City = venue.City,
            Location = new LocationDto { Lat = location.Lat, Lng = location.Lng },
            IsActive = venue.IsActive
        };
    }

    /// <summary>
    /// Get venue statistics.
    /// </summary>
    public async Task<VenueStatsDto> GetVenueStatsAsync(int venueId, int tenantId)
    {
        var venue = await GetVenueByIdAsync(venueId, tenantId);
        if (venue == null)
        {
            throw new KeyNotFoundException("Venue not found");
        }

        // Total matches
        var totalMatches = await _context.Matches
            .CountAsync(m => m.VenueId == venueId && m.TenantId == tenantId);

        // Total unique players
        var totalPlayers = await _context.MatchPlayers
            .Where(mp => mp.Match.VenueId == venueId && mp.Match.TenantId == tenantId)
            .Select(mp => mp.UserId)
            .Distinct()
            .CountAsync();

        // Peak times (by hour)
        var matches = await _context.Matches
            .Where(m => m.VenueId == venueId && m.TenantId == tenantId)
            .ToListAsync();

        var hourCounts = matches
            .GroupBy(m => m.DateTime.Hour)
            .Select(g => new PeakTimeDto
            {
                Hour = g.Key,
                Count = g.Count()
            })
            .OrderBy(p => p.Hour)
            .ToList();

        return new VenueStatsDto
        {
            VenueId = venue.Id,
            VenueName = venue.Name,
            TotalMatches = totalMatches,
            TotalPlayers = totalPlayers,
            PeakTimes = hourCounts
        };
    }
}
