using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using PlatformCore.Models;

namespace UnifiedPlatform.Applications.Queues.Models;

/// <summary>
/// Queues application Queue model - namespaced as q_queues.
/// </summary>
public class QQueue
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;

    public int? TtlSeconds { get; set; } // null means no expiration

    [Required]
    public bool IsPaused { get; set; } = false;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; }

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;

    public ICollection<QQueueEntry> Entries { get; set; } = new List<QQueueEntry>();
}
