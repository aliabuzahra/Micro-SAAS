using Microsoft.AspNetCore.Mvc;
using PlatformCore.DTOs.Auth;
using PlatformCore.Services;
using PlatformCore.Core.Security;

namespace PlatformCore.Controllers;

/// <summary>
/// Authentication controller for platform users.
/// </summary>
[ApiController]
[Route("api/v1/platform/auth")]
public class AuthController : ControllerBase
{
    private readonly IAuthService _authService;
    private readonly ITenantService _tenantService;
    private readonly JwtService _jwtService;
    private readonly ILogger<AuthController> _logger;

    public AuthController(
        IAuthService authService,
        ITenantService tenantService,
        JwtService jwtService,
        ILogger<AuthController> logger)
    {
        _authService = authService;
        _tenantService = tenantService;
        _jwtService = jwtService;
        _logger = logger;
    }

    /// <summary>
    /// Register a new platform user.
    /// </summary>
    [HttpPost("register")]
    [ProducesResponseType(typeof(TokenResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<TokenResponseDto>> Register([FromBody] RegisterRequestDto dto)
    {
        try
        {
            var user = await _authService.RegisterUserAsync(dto);
            var tenant = await _tenantService.GetTenantByIdAsync(dto.TenantId);
            
            if (tenant == null)
            {
                return BadRequest(new { detail = "Tenant not found" });
            }

            var token = _jwtService.GenerateToken(user, tenant);

            return Ok(new TokenResponseDto
            {
                AccessToken = token,
                TokenType = "bearer",
                TenantId = tenant.Id,
                UserId = user.Id
            });
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
        catch (KeyNotFoundException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Login platform user.
    /// </summary>
    [HttpPost("login")]
    [ProducesResponseType(typeof(TokenResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status401Unauthorized)]
    public async Task<ActionResult<TokenResponseDto>> Login([FromBody] LoginRequestDto dto)
    {
        try
        {
            var user = await _authService.VerifyCredentialsAsync(dto.Email, dto.Password, dto.TenantId);

            if (user == null)
            {
                return Unauthorized(new { detail = "Incorrect email or password" });
            }

            var tenant = await _tenantService.GetTenantByIdAsync(dto.TenantId);
            if (tenant == null)
            {
                return Unauthorized(new { detail = "Tenant not found" });
            }

            var token = _jwtService.GenerateToken(user, tenant);

            return Ok(new TokenResponseDto
            {
                AccessToken = token,
                TokenType = "bearer",
                TenantId = tenant.Id,
                UserId = user.Id
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error during login");
            return StatusCode(500, new { detail = "An error occurred during login" });
        }
    }
}
