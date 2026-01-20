using FootballPlayers.Api.DTOs.Venue;
using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Interface for venue service operations.
/// </summary>
public interface IVenueService
{
    Task<Venue> CreateVenueAsync(VenueCreateDto dto, int tenantId);
    Task<Venue?> GetVenueByIdAsync(int venueId, int tenantId);
    Task<VenueResponseDto> ToResponseDtoAsync(Venue venue);
    Task<VenueStatsDto> GetVenueStatsAsync(int venueId, int tenantId);
}
