using PlatformCore.DTOs.Usage;
using PlatformCore.Models;

namespace PlatformCore.Services;

/// <summary>
/// Interface for usage tracking service operations.
/// </summary>
public interface IUsageTrackingService
{
    Task TrackUsageAsync(int tenantId, string applicationName, string metricType, int count = 1);
    Task<List<UsageTrackingDto>> GetUsageAsync(int tenantId, string? applicationName = null);
    Task<UsageSummaryDto> GetUsageSummaryAsync(int tenantId, string applicationName, DateTime? periodStart = null, DateTime? periodEnd = null);
    Task<bool> CheckLimitAsync(int tenantId, string applicationName, string metricType, int currentUsage);
}
