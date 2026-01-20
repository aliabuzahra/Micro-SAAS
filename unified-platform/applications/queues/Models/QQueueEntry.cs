using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace UnifiedPlatform.Applications.Queues.Models;

/// <summary>
/// Queues application QueueEntry model - namespaced as q_queue_entries.
/// </summary>
public enum QQueueState
{
    Waiting,
    Active,
    Released,
    Expired
}

public class QQueueEntry
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int QueueId { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Column(TypeName = "jsonb")]
    public string? EntryData { get; set; } // Optional metadata

    [Required]
    public QQueueState State { get; set; } = QQueueState.Waiting;

    public DateTime? JoinedAt { get; set; }

    public DateTime? ReleasedAt { get; set; }

    public DateTime? ExpiresAt { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; }

    // Navigation properties
    [ForeignKey("QueueId")]
    public QQueue Queue { get; set; } = null!;

    [ForeignKey("TenantId")]
    public PlatformCore.Models.Tenant Tenant { get; set; } = null!;
}
