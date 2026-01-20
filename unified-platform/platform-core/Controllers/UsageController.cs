using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using PlatformCore.DTOs.Usage;
using PlatformCore.Services;
using PlatformCore.Core.Security;

namespace PlatformCore.Controllers;

/// <summary>
/// Usage controller for usage tracking and monitoring.
/// </summary>
[ApiController]
[Route("api/v1/platform/usage")]
[Authorize]
public class UsageController : ControllerBase
{
    private readonly IUsageTrackingService _usageService;
    private readonly ILogger<UsageController> _logger;

    public UsageController(
        IUsageTrackingService usageService,
        ILogger<UsageController> logger)
    {
        _usageService = usageService;
        _logger = logger;
    }

    /// <summary>
    /// Get usage for current tenant.
    /// </summary>
    [HttpGet]
    [ProducesResponseType(typeof(List<UsageTrackingDto>), StatusCodes.Status200OK)]
    public async Task<ActionResult<List<UsageTrackingDto>>> GetUsage([FromQuery] string? application = null)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found in token");

        var usage = await _usageService.GetUsageAsync(tenantId, application);
        return Ok(usage);
    }

    /// <summary>
    /// Get usage summary for application.
    /// </summary>
    [HttpGet("summary")]
    [ProducesResponseType(typeof(UsageSummaryDto), StatusCodes.Status200OK)]
    public async Task<ActionResult<UsageSummaryDto>> GetUsageSummary(
        [FromQuery] string application,
        [FromQuery] DateTime? periodStart = null,
        [FromQuery] DateTime? periodEnd = null)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found in token");

        var summary = await _usageService.GetUsageSummaryAsync(tenantId, application, periodStart, periodEnd);
        return Ok(summary);
    }
}
