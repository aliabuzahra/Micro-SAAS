namespace PlatformCore.DTOs.Usage;

/// <summary>
/// Response DTO for usage tracking information.
/// </summary>
public class UsageTrackingDto
{
    public int Id { get; set; }
    public int TenantId { get; set; }
    public string ApplicationName { get; set; } = string.Empty;
    public string MetricType { get; set; } = string.Empty;
    public int Count { get; set; }
    public DateTime? PeriodStart { get; set; }
    public DateTime? PeriodEnd { get; set; }
    public DateTime CreatedAt { get; set; }
}
