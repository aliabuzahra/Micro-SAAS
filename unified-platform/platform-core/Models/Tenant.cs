using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PlatformCore.Models;

/// <summary>
/// Tenant model for multi-tenant architecture.
/// Shared across all applications in the unified platform.
/// </summary>
public class Tenant
{
    [Key]
    public int Id { get; set; }

    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;

    [Required]
    [MaxLength(255)]
    public string ApiKey { get; set; } = string.Empty;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; }

    // Navigation properties
    public ICollection<PlatformUser> Users { get; set; } = new List<PlatformUser>();
    public ICollection<Subscription> Subscriptions { get; set; } = new List<Subscription>();
    public ICollection<UsageTracking> UsageTracking { get; set; } = new List<UsageTracking>();
    public ICollection<Invoice> Invoices { get; set; } = new List<Invoice>();
    public ICollection<ApiKey> ApiKeys { get; set; } = new List<ApiKey>();

    /// <summary>
    /// Generate a secure API key for the tenant.
    /// </summary>
    public static string GenerateApiKey()
    {
        return Convert.ToBase64String(System.Security.Cryptography.RandomNumberGenerator.GetBytes(32));
    }
}
