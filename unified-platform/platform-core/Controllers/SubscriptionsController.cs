using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using PlatformCore.DTOs.Subscription;
using PlatformCore.Services;
using PlatformCore.Core.Security;
using System.Security.Claims;

namespace PlatformCore.Controllers;

/// <summary>
/// Subscriptions controller for subscription management.
/// </summary>
[ApiController]
[Route("api/v1/platform/subscriptions")]
[Authorize]
public class SubscriptionsController : ControllerBase
{
    private readonly ISubscriptionService _subscriptionService;
    private readonly ILogger<SubscriptionsController> _logger;

    public SubscriptionsController(
        ISubscriptionService subscriptionService,
        ILogger<SubscriptionsController> logger)
    {
        _subscriptionService = subscriptionService;
        _logger = logger;
    }

    /// <summary>
    /// Get current tenant subscription.
    /// </summary>
    [HttpGet]
    [ProducesResponseType(typeof(SubscriptionResponseDto), StatusCodes.Status200OK)]
    public async Task<ActionResult<SubscriptionResponseDto>> GetSubscription()
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found in token");

        var subscription = await _subscriptionService.GetSubscriptionAsync(tenantId);

        return Ok(new SubscriptionResponseDto
        {
            Id = subscription.Id,
            TenantId = subscription.TenantId,
            PlanType = subscription.PlanType,
            Status = subscription.Status,
            CurrentPeriodStart = subscription.CurrentPeriodStart,
            CurrentPeriodEnd = subscription.CurrentPeriodEnd,
            CreatedAt = subscription.CreatedAt
        });
    }

    /// <summary>
    /// Update subscription plan.
    /// </summary>
    [HttpPut]
    [ProducesResponseType(typeof(SubscriptionResponseDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<SubscriptionResponseDto>> UpdateSubscription([FromBody] SubscriptionUpdateDto dto)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found in token");

        try
        {
            var subscription = await _subscriptionService.UpdateSubscriptionAsync(tenantId, dto);

            return Ok(new SubscriptionResponseDto
            {
                Id = subscription.Id,
                TenantId = subscription.TenantId,
                PlanType = subscription.PlanType,
                Status = subscription.Status,
                CurrentPeriodStart = subscription.CurrentPeriodStart,
                CurrentPeriodEnd = subscription.CurrentPeriodEnd,
                CreatedAt = subscription.CreatedAt
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error updating subscription");
            return BadRequest(new { detail = ex.Message });
        }
    }
}
