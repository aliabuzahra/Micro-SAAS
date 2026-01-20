using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PlatformCore.Models;

/// <summary>
/// Subscription model - shared billing across all applications.
/// </summary>
public enum SubscriptionPlan
{
    Free,
    Basic,
    Pro,
    Enterprise
}

public enum SubscriptionStatus
{
    Active,
    Cancelled,
    PastDue,
    Expired
}

public class Subscription
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    public SubscriptionPlan PlanType { get; set; } = SubscriptionPlan.Free;

    [Required]
    public SubscriptionStatus Status { get; set; } = SubscriptionStatus.Active;

    public DateTime? CurrentPeriodStart { get; set; }

    public DateTime? CurrentPeriodEnd { get; set; }

    [MaxLength(255)]
    public string? StripeSubscriptionId { get; set; }

    [MaxLength(255)]
    public string? StripeCustomerId { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; }

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;
}
