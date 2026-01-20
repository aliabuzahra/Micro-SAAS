using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PlatformCore.Models;

/// <summary>
/// Usage tracking model - tracks usage across all applications.
/// </summary>
public enum UsageMetricType
{
    ApiCall,
    QueueOperation,
    MatchCreation,
    RatingCreation,
    Custom
}

public class UsageTracking
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    [MaxLength(100)]
    public string ApplicationName { get; set; } = string.Empty; // 'football_players', 'queues'

    [Required]
    [MaxLength(100)]
    public string MetricType { get; set; } = string.Empty;

    [Required]
    public int Count { get; set; } = 0;

    public DateTime? PeriodStart { get; set; }

    public DateTime? PeriodEnd { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;
}
