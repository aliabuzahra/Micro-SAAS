using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Models;
using PlatformCore.DTOs.Usage;
using PlatformCore.Services;

namespace PlatformCore.Services;

/// <summary>
/// Service for usage tracking operations.
/// </summary>
public class UsageTrackingService : IUsageTrackingService
{
    private readonly PlatformDbContext _context;
    private readonly ISubscriptionService _subscriptionService;

    public UsageTrackingService(PlatformDbContext context, ISubscriptionService subscriptionService)
    {
        _context = context;
        _subscriptionService = subscriptionService;
    }

    /// <summary>
    /// Track usage for a tenant and application.
    /// </summary>
    public async Task TrackUsageAsync(int tenantId, string applicationName, string metricType, int count = 1)
    {
        var now = DateTime.UtcNow;
        var periodStart = new DateTime(now.Year, now.Month, 1);
        var periodEnd = periodStart.AddMonths(1).AddDays(-1);

        var existing = await _context.UsageTracking
            .FirstOrDefaultAsync(u =>
                u.TenantId == tenantId &&
                u.ApplicationName == applicationName &&
                u.MetricType == metricType &&
                u.PeriodStart == periodStart);

        if (existing != null)
        {
            existing.Count += count;
            await _context.SaveChangesAsync();
        }
        else
        {
            var usage = new UsageTracking
            {
                TenantId = tenantId,
                ApplicationName = applicationName,
                MetricType = metricType,
                Count = count,
                PeriodStart = periodStart,
                PeriodEnd = periodEnd,
                CreatedAt = now
            };

            _context.UsageTracking.Add(usage);
            await _context.SaveChangesAsync();
        }
    }

    /// <summary>
    /// Get usage for tenant, optionally filtered by application.
    /// </summary>
    public async Task<List<UsageTrackingDto>> GetUsageAsync(int tenantId, string? applicationName = null)
    {
        var query = _context.UsageTracking
            .Where(u => u.TenantId == tenantId);

        if (!string.IsNullOrEmpty(applicationName))
        {
            query = query.Where(u => u.ApplicationName == applicationName);
        }

        var usage = await query
            .OrderByDescending(u => u.CreatedAt)
            .ToListAsync();

        return usage.Select(u => new UsageTrackingDto
        {
            Id = u.Id,
            TenantId = u.TenantId,
            ApplicationName = u.ApplicationName,
            MetricType = u.MetricType,
            Count = u.Count,
            PeriodStart = u.PeriodStart,
            PeriodEnd = u.PeriodEnd,
            CreatedAt = u.CreatedAt
        }).ToList();
    }

    /// <summary>
    /// Get usage summary for tenant and application.
    /// </summary>
    public async Task<UsageSummaryDto> GetUsageSummaryAsync(int tenantId, string applicationName, DateTime? periodStart = null, DateTime? periodEnd = null)
    {
        var now = DateTime.UtcNow;
        var start = periodStart ?? new DateTime(now.Year, now.Month, 1);
        var end = periodEnd ?? start.AddMonths(1).AddDays(-1);

        var usage = await _context.UsageTracking
            .Where(u =>
                u.TenantId == tenantId &&
                u.ApplicationName == applicationName &&
                u.PeriodStart >= start &&
                u.PeriodEnd <= end)
            .ToListAsync();

        var metrics = usage.ToDictionary(
            u => u.MetricType,
            u => u.Count,
            StringComparer.OrdinalIgnoreCase);

        return new UsageSummaryDto
        {
            TenantId = tenantId,
            ApplicationName = applicationName,
            Metrics = metrics,
            PeriodStart = start,
            PeriodEnd = end
        };
    }

    /// <summary>
    /// Check if usage is within limits.
    /// </summary>
    public async Task<bool> CheckLimitAsync(int tenantId, string applicationName, string metricType, int currentUsage)
    {
        // Map application-specific metrics to plan limits
        var limitName = applicationName switch
        {
            "queues" => "queues_per_tenant",
            "football_players" => "matches_per_month",
            _ => "api_calls_per_month"
        };

        return await _subscriptionService.CheckPlanLimitAsync(tenantId, limitName, currentUsage);
    }
}
