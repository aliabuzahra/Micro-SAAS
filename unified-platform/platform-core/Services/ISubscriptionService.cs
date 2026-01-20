using PlatformCore.DTOs.Subscription;
using PlatformCore.Models;

namespace PlatformCore.Services;

/// <summary>
/// Interface for subscription service operations.
/// </summary>
public interface ISubscriptionService
{
    Task<Subscription> GetSubscriptionAsync(int tenantId);
    Task<Subscription> CreateDefaultSubscriptionAsync(int tenantId);
    Task<Subscription> UpdateSubscriptionAsync(int tenantId, SubscriptionUpdateDto dto);
    Task<SubscriptionPlan> GetPlanTypeAsync(int tenantId);
    Task<bool> CheckPlanLimitAsync(int tenantId, string limitName, int currentUsage);
}
