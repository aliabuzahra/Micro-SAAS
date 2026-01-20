using Microsoft.AspNetCore.Mvc;
using FootballPlayers.Api.DTOs.Auth;
using FootballPlayers.Api.Services;
using FootballPlayers.Api.Core.Security;
using System.Security.Claims;

namespace FootballPlayers.Api.Controllers;

/// <summary>
/// Authentication controller for user registration and login.
/// </summary>
[ApiController]
[Route("api/v1/auth")]
public class AuthController : ControllerBase
{
    private readonly IUserService _userService;
    private readonly JwtService _jwtService;
    private readonly ILogger<AuthController> _logger;

    public AuthController(
        IUserService userService,
        JwtService jwtService,
        ILogger<AuthController> logger)
    {
        _userService = userService;
        _jwtService = jwtService;
        _logger = logger;
    }

    /// <summary>
    /// Register a new user.
    /// </summary>
    [HttpPost("register")]
    [ProducesResponseType(typeof(TokenResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<TokenResponse>> Register([FromBody] RegisterRequest request)
    {
        try
        {
            // TODO: Verify OTP (currently stub)
            if (string.IsNullOrEmpty(request.Otp))
            {
                return BadRequest(new { detail = "Invalid OTP" });
            }

            // TODO: Get tenant from request or create default tenant
            // For now, using tenant_id = 1 as default
            var tenantId = 1;

            var user = await _userService.CreateUserAsync(request, tenantId);
            var token = _jwtService.GenerateToken(user);

            return Ok(new TokenResponse
            {
                AccessToken = token,
                TokenType = "bearer"
            });
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Login user.
    /// </summary>
    [HttpPost("login")]
    [ProducesResponseType(typeof(TokenResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    public async Task<ActionResult<TokenResponse>> Login([FromBody] LoginRequest request)
    {
        try
        {
            // TODO: Verify OTP (currently stub)
            if (string.IsNullOrEmpty(request.Otp))
            {
                return BadRequest(new { detail = "Invalid OTP" });
            }

            // TODO: Get tenant from request or determine from email
            // For now, using tenant_id = 1 as default
            var tenantId = 1;

            var user = await _userService.VerifyUserCredentialsAsync(request.Email, request.Password, tenantId);

            if (user == null)
            {
                return Unauthorized(new { detail = "Incorrect email or password" });
            }

            var token = _jwtService.GenerateToken(user);

            return Ok(new TokenResponse
            {
                AccessToken = token,
                TokenType = "bearer"
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error during login");
            return StatusCode(500, new { detail = "An error occurred during login" });
        }
    }
}
