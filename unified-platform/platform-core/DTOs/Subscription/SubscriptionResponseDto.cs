using PlatformCore.Models;

namespace PlatformCore.DTOs.Subscription;

/// <summary>
/// Response DTO for subscription information.
/// </summary>
public class SubscriptionResponseDto
{
    public int Id { get; set; }
    public int TenantId { get; set; }
    public SubscriptionPlan PlanType { get; set; }
    public SubscriptionStatus Status { get; set; }
    public DateTime? CurrentPeriodStart { get; set; }
    public DateTime? CurrentPeriodEnd { get; set; }
    public DateTime CreatedAt { get; set; }
}
