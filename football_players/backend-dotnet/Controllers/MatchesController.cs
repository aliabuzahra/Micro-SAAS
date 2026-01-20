using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using FootballPlayers.Api.DTOs.Match;
using FootballPlayers.Api.Services;
using FootballPlayers.Api.Core.Security;
using System.Security.Claims;

namespace FootballPlayers.Api.Controllers;

/// <summary>
/// Matches controller for match operations.
/// </summary>
[ApiController]
[Route("api/v1/matches")]
[Authorize]
public class MatchesController : ControllerBase
{
    private readonly IMatchService _matchService;
    private readonly ILogger<MatchesController> _logger;

    public MatchesController(
        IMatchService matchService,
        ILogger<MatchesController> logger)
    {
        _matchService = matchService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new match.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(typeof(MatchResponseDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<MatchResponseDto>> CreateMatch([FromBody] MatchCreateDto dto)
    {
        var creatorId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var match = await _matchService.CreateMatchAsync(dto, creatorId, tenantId);
            var response = await _matchService.ToResponseDtoAsync(match, tenantId);
            return CreatedAtAction(nameof(GetMatch), new { matchId = match.Id }, response);
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error creating match");
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// List matches, optionally filtered by city.
    /// </summary>
    [HttpGet]
    [ProducesResponseType(typeof(List<MatchResponseDto>), StatusCodes.Status200OK)]
    public async Task<ActionResult<List<MatchResponseDto>>> ListMatches([FromQuery] string? city = null)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        var matches = await _matchService.ListMatchesAsync(tenantId, city);
        var responses = new List<MatchResponseDto>();

        foreach (var match in matches)
        {
            var response = await _matchService.ToResponseDtoAsync(match, tenantId);
            responses.Add(response);
        }

        return Ok(responses);
    }

    /// <summary>
    /// Get match by ID.
    /// </summary>
    [HttpGet("{matchId}")]
    [ProducesResponseType(typeof(MatchResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<MatchResponseDto>> GetMatch(int matchId)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        var match = await _matchService.GetMatchByIdAsync(matchId, tenantId);
        if (match == null)
        {
            return NotFound(new { detail = "Match not found" });
        }

        var response = await _matchService.ToResponseDtoAsync(match, tenantId);
        return Ok(response);
    }

    /// <summary>
    /// Join a match.
    /// </summary>
    [HttpPost("{matchId}/join")]
    [ProducesResponseType(typeof(MatchResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<MatchResponseDto>> JoinMatch(int matchId)
    {
        var userId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            await _matchService.JoinMatchAsync(matchId, userId, tenantId);
            var match = await _matchService.GetMatchByIdAsync(matchId, tenantId);
            if (match == null)
            {
                return NotFound(new { detail = "Match not found" });
            }

            var response = await _matchService.ToResponseDtoAsync(match, tenantId);
            return Ok(response);
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Mark match as completed (creator only).
    /// </summary>
    [HttpPost("{matchId}/complete")]
    [ProducesResponseType(typeof(MatchResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    [ProducesResponseType(StatusCodes.Status403Forbidden)]
    public async Task<ActionResult<MatchResponseDto>> CompleteMatch(int matchId)
    {
        var creatorId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var match = await _matchService.CompleteMatchAsync(matchId, creatorId, tenantId);
            var response = await _matchService.ToResponseDtoAsync(match, tenantId);
            return Ok(response);
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
        catch (UnauthorizedAccessException ex)
        {
            return StatusCode(403, new { detail = ex.Message });
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }
}
