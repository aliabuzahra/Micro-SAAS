using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using UnifiedPlatform.Applications.FootballPlayers.Services;
using UnifiedPlatform.Applications.FootballPlayers.DTOs;
using PlatformCore.Core.Security;
using System.Security.Claims;

namespace UnifiedPlatform.Applications.FootballPlayers.Controllers;

/// <summary>
/// Football Players Matches controller - integrated with platform core.
/// </summary>
[ApiController]
[Route("api/v1/applications/football-players/matches")]
[Authorize]
public class FpMatchesController : ControllerBase
{
    private readonly FpMatchService _matchService;
    private readonly ILogger<FpMatchesController> _logger;

    public FpMatchesController(
        FpMatchService matchService,
        ILogger<FpMatchesController> logger)
    {
        _matchService = matchService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new match.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult> CreateMatch([FromBody] FpMatchCreateDto dto)
    {
        var creatorId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        try
        {
            var match = await _matchService.CreateMatchAsync(dto, creatorId, tenantId);
            return CreatedAtAction(nameof(GetMatch), new { matchId = match.Id }, match);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Get match by ID.
    /// </summary>
    [HttpGet("{matchId}")]
    [ProducesResponseType(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult> GetMatch(int matchId)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        var match = await _matchService.GetMatchByIdAsync(matchId, tenantId);
        if (match == null)
        {
            return NotFound(new { detail = "Match not found" });
        }

        return Ok(match);
    }

    /// <summary>
    /// List matches.
    /// </summary>
    [HttpGet]
    [ProducesResponseType(StatusCodes.Status200OK)]
    public async Task<ActionResult> ListMatches([FromQuery] string? city = null)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        var matches = await _matchService.ListMatchesAsync(tenantId, city);
        return Ok(matches);
    }
}
