namespace PlatformCore.DTOs.Usage;

/// <summary>
/// Response DTO for usage summary.
/// </summary>
public class UsageSummaryDto
{
    public int TenantId { get; set; }
    public string ApplicationName { get; set; } = string.Empty;
    public Dictionary<string, int> Metrics { get; set; } = new();
    public DateTime PeriodStart { get; set; }
    public DateTime PeriodEnd { get; set; }
}
