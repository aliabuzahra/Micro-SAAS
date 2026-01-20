using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using FootballPlayers.Api.DTOs.User;
using FootballPlayers.Api.Services;
using FootballPlayers.Api.Core.Security;
using System.Security.Claims;

namespace FootballPlayers.Api.Controllers;

/// <summary>
/// Users controller for user profile operations.
/// </summary>
[ApiController]
[Route("api/v1/users")]
[Authorize]
public class UsersController : ControllerBase
{
    private readonly IUserService _userService;
    private readonly ILogger<UsersController> _logger;

    public UsersController(
        IUserService userService,
        ILogger<UsersController> logger)
    {
        _userService = userService;
        _logger = logger;
    }

    /// <summary>
    /// Get current user profile.
    /// </summary>
    [HttpGet("me")]
    [ProducesResponseType(typeof(UserResponseDto), StatusCodes.Status200OK)]
    public async Task<ActionResult<UserResponseDto>> GetCurrentUser()
    {
        var userId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier) ?? "0");
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var user = await _userService.GetUserResponseAsync(userId, tenantId);
            return Ok(user);
        }
        catch (KeyNotFoundException)
        {
            return NotFound(new { detail = "User not found" });
        }
    }

    /// <summary>
    /// Get user profile by ID.
    /// </summary>
    [HttpGet("{userId}")]
    [ProducesResponseType(typeof(UserResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<UserResponseDto>> GetUser(int userId)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? 1;

        try
        {
            var user = await _userService.GetUserResponseAsync(userId, tenantId);
            return Ok(user);
        }
        catch (KeyNotFoundException)
        {
            return NotFound(new { detail = "User not found" });
        }
    }
}
