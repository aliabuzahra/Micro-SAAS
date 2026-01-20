using System.ComponentModel.DataAnnotations;
using PlatformCore.Models;

namespace PlatformCore.DTOs.Subscription;

/// <summary>
/// Request DTO for updating subscription.
/// </summary>
public class SubscriptionUpdateDto
{
    [Required]
    public SubscriptionPlan PlanType { get; set; }
}
