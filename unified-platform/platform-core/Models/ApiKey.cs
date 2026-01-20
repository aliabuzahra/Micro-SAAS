using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PlatformCore.Models;

/// <summary>
/// API Key model - shared authentication across all applications.
/// </summary>
public class ApiKey
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    [MaxLength(255)]
    public string KeyHash { get; set; } = string.Empty;

    [MaxLength(255)]
    public string? Name { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? LastUsedAt { get; set; }

    public bool IsActive { get; set; } = true;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;
}
