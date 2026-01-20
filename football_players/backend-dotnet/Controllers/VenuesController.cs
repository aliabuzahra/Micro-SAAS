using Microsoft.AspNetCore.Mvc;
using FootballPlayers.Api.DTOs.Venue;
using FootballPlayers.Api.Services;
using FootballPlayers.Api.Core.Security;
using System.Security.Claims;

namespace FootballPlayers.Api.Controllers;

/// <summary>
/// Venues controller for venue operations.
/// </summary>
[ApiController]
[Route("api/v1/venues")]
public class VenuesController : ControllerBase
{
    private readonly IVenueService _venueService;
    private readonly ILogger<VenuesController> _logger;

    public VenuesController(
        IVenueService venueService,
        ILogger<VenuesController> logger)
    {
        _venueService = venueService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new venue.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(typeof(VenueResponseDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<VenueResponseDto>> CreateVenue([FromBody] VenueCreateDto dto)
    {
        // TODO: Get tenant from authenticated context
        // For now, using tenant_id = 1 as default
        var tenantId = 1;

        try
        {
            var venue = await _venueService.CreateVenueAsync(dto, tenantId);
            var response = await _venueService.ToResponseDtoAsync(venue);
            return CreatedAtAction(nameof(GetVenue), new { venueId = venue.Id }, response);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error creating venue");
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Get venue by ID.
    /// </summary>
    [HttpGet("{venueId}")]
    [ProducesResponseType(typeof(VenueResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<VenueResponseDto>> GetVenue(int venueId)
    {
        // TODO: Get tenant from authenticated context
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        var venue = await _venueService.GetVenueByIdAsync(venueId, tenantId);
        if (venue == null)
        {
            return NotFound(new { detail = "Venue not found" });
        }

        var response = await _venueService.ToResponseDtoAsync(venue);
        return Ok(response);
    }

    /// <summary>
    /// Get venue statistics.
    /// </summary>
    [HttpGet("{venueId}/stats")]
    [ProducesResponseType(typeof(VenueStatsDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<VenueStatsDto>> GetVenueStats(int venueId)
    {
        // TODO: Get tenant from authenticated context
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var stats = await _venueService.GetVenueStatsAsync(venueId, tenantId);
            return Ok(stats);
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
    }
}
