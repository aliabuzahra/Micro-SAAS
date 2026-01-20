using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Models;
using PlatformCore.DTOs.Subscription;

namespace PlatformCore.Services;

/// <summary>
/// Service for subscription management operations.
/// </summary>
public class SubscriptionService : ISubscriptionService
{
    private readonly PlatformDbContext _context;

    // Plan limits configuration
    private static readonly Dictionary<SubscriptionPlan, Dictionary<string, int>> PlanLimits = new()
    {
        [SubscriptionPlan.Free] = new Dictionary<string, int>
        {
            { "api_calls_per_month", 1000 },
            { "queues_per_tenant", 5 },
            { "matches_per_month", 10 },
            { "users_per_tenant", 10 }
        },
        [SubscriptionPlan.Basic] = new Dictionary<string, int>
        {
            { "api_calls_per_month", 10000 },
            { "queues_per_tenant", 50 },
            { "matches_per_month", 100 },
            { "users_per_tenant", 100 }
        },
        [SubscriptionPlan.Pro] = new Dictionary<string, int>
        {
            { "api_calls_per_month", 100000 },
            { "queues_per_tenant", 500 },
            { "matches_per_month", 1000 },
            { "users_per_tenant", 1000 }
        },
        [SubscriptionPlan.Enterprise] = new Dictionary<string, int>
        {
            { "api_calls_per_month", -1 }, // Unlimited
            { "queues_per_tenant", -1 },
            { "matches_per_month", -1 },
            { "users_per_tenant", -1 }
        }
    };

    public SubscriptionService(PlatformDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Get subscription for tenant.
    /// </summary>
    public async Task<Subscription> GetSubscriptionAsync(int tenantId)
    {
        var subscription = await _context.Subscriptions
            .FirstOrDefaultAsync(s => s.TenantId == tenantId);

        if (subscription == null)
        {
            // Create default if doesn't exist
            return await CreateDefaultSubscriptionAsync(tenantId);
        }

        return subscription;
    }

    /// <summary>
    /// Create default FREE subscription for tenant.
    /// </summary>
    public async Task<Subscription> CreateDefaultSubscriptionAsync(int tenantId)
    {
        var subscription = new Subscription
        {
            TenantId = tenantId,
            PlanType = SubscriptionPlan.Free,
            Status = SubscriptionStatus.Active,
            CurrentPeriodStart = DateTime.UtcNow,
            CurrentPeriodEnd = DateTime.UtcNow.AddYears(1),
            CreatedAt = DateTime.UtcNow
        };

        _context.Subscriptions.Add(subscription);
        await _context.SaveChangesAsync();

        return subscription;
    }

    /// <summary>
    /// Update subscription plan.
    /// </summary>
    public async Task<Subscription> UpdateSubscriptionAsync(int tenantId, SubscriptionUpdateDto dto)
    {
        var subscription = await GetSubscriptionAsync(tenantId);

        subscription.PlanType = dto.PlanType;
        subscription.UpdatedAt = DateTime.UtcNow;

        // Update billing period if upgrading
        if (dto.PlanType != SubscriptionPlan.Free)
        {
            subscription.CurrentPeriodStart = DateTime.UtcNow;
            subscription.CurrentPeriodEnd = DateTime.UtcNow.AddMonths(1);
        }

        await _context.SaveChangesAsync();

        return subscription;
    }

    /// <summary>
    /// Get plan type for tenant.
    /// </summary>
    public async Task<SubscriptionPlan> GetPlanTypeAsync(int tenantId)
    {
        var subscription = await GetSubscriptionAsync(tenantId);
        return subscription.PlanType;
    }

    /// <summary>
    /// Check if usage is within plan limits.
    /// </summary>
    public async Task<bool> CheckPlanLimitAsync(int tenantId, string limitName, int currentUsage)
    {
        var subscription = await GetSubscriptionAsync(tenantId);
        var plan = subscription.PlanType;

        if (!PlanLimits.ContainsKey(plan))
        {
            return false;
        }

        var limits = PlanLimits[plan];
        if (!limits.ContainsKey(limitName))
        {
            return false;
        }

        var limit = limits[limitName];

        // -1 means unlimited
        if (limit == -1)
        {
            return true;
        }

        return currentUsage < limit;
    }
}
