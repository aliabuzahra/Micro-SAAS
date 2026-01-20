using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using PlatformCore.DTOs.Tenant;
using PlatformCore.Services;
using PlatformCore.Core.Security;
using System.Security.Claims;

namespace PlatformCore.Controllers;

/// <summary>
/// Tenants controller for tenant management.
/// </summary>
[ApiController]
[Route("api/v1/platform/tenants")]
public class TenantsController : ControllerBase
{
    private readonly ITenantService _tenantService;
    private readonly ILogger<TenantsController> _logger;

    public TenantsController(
        ITenantService tenantService,
        ILogger<TenantsController> logger)
    {
        _tenantService = tenantService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new tenant.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(typeof(TenantResponseDto), StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<TenantResponseDto>> CreateTenant([FromBody] TenantCreateDto dto)
    {
        try
        {
            var tenant = await _tenantService.CreateTenantAsync(dto);
            var response = await _tenantService.GetTenantResponseAsync(tenant.Id);
            return CreatedAtAction(nameof(GetTenant), new { tenantId = tenant.Id }, response);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Get tenant by ID.
    /// </summary>
    [HttpGet("{tenantId}")]
    [ProducesResponseType(typeof(TenantResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult<TenantResponseDto>> GetTenant(int tenantId)
    {
        try
        {
            var response = await _tenantService.GetTenantResponseAsync(tenantId);
            return Ok(response);
        }
        catch (KeyNotFoundException)
        {
            return NotFound(new { detail = "Tenant not found" });
        }
    }

    /// <summary>
    /// Generate new API key for tenant.
    /// </summary>
    [HttpPost("{tenantId}/api-keys/rotate")]
    [ProducesResponseType(typeof(object), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult> RotateApiKey(int tenantId)
    {
        try
        {
            var newApiKey = await _tenantService.GenerateApiKeyAsync(tenantId);
            return Ok(new { api_key = newApiKey });
        }
        catch (KeyNotFoundException)
        {
            return NotFound(new { detail = "Tenant not found" });
        }
    }
}
