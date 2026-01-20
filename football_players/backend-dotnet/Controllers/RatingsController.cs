using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using FootballPlayers.Api.DTOs.Rating;
using FootballPlayers.Api.Services;
using FootballPlayers.Api.Core.Security;
using System.Security.Claims;

namespace FootballPlayers.Api.Controllers;

/// <summary>
/// Ratings controller for rating operations.
/// </summary>
[ApiController]
[Route("api/v1/ratings")]
[Authorize]
public class RatingsController : ControllerBase
{
    private readonly IRatingService _ratingService;
    private readonly ILogger<RatingsController> _logger;

    public RatingsController(
        IRatingService ratingService,
        ILogger<RatingsController> logger)
    {
        _ratingService = ratingService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new rating.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(typeof(RatingResponseDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<RatingResponseDto>> CreateRating([FromBody] RatingCreateDto dto)
    {
        var fromUserId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var rating = await _ratingService.CreateRatingAsync(dto, fromUserId, tenantId);
            var response = await _ratingService.ToResponseDtoAsync(rating, tenantId);
            return CreatedAtAction(nameof(GetUserRatings), new { userId = dto.ToUserId }, response);
        }
        catch (KeyNotFoundException ex)
        {
            return NotFound(new { detail = ex.Message });
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Get all ratings for a user.
    /// </summary>
    [HttpGet("users/{userId}")]
    [ProducesResponseType(typeof(List<RatingResponseDto>), StatusCodes.Status200OK)]
    public async Task<ActionResult<List<RatingResponseDto>>> GetUserRatings(int userId)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        var ratings = await _ratingService.GetUserRatingsAsync(userId, tenantId);
        var responses = new List<RatingResponseDto>();

        foreach (var rating in ratings)
        {
            var response = await _ratingService.ToResponseDtoAsync(rating, tenantId);
            responses.Add(response);
        }

        return Ok(responses);
    }
}
