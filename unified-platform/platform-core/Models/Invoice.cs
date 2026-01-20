using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PlatformCore.Models;

/// <summary>
/// Invoice model - shared billing across all applications.
/// </summary>
public enum InvoiceStatus
{
    Draft,
    Open,
    Paid,
    Void,
    Uncollectible
}

public class Invoice
{
    [Key]
    public int Id { get; set; }

    [Required]
    public int TenantId { get; set; }

    [Required]
    [Column(TypeName = "decimal(10,2)")]
    public decimal Amount { get; set; }

    [Required]
    public InvoiceStatus Status { get; set; } = InvoiceStatus.Draft;

    public DateTime? DueDate { get; set; }

    public DateTime? PaidAt { get; set; }

    [MaxLength(255)]
    public string? StripeInvoiceId { get; set; }

    [MaxLength(255)]
    public string? StripePaymentIntentId { get; set; }

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    // Navigation properties
    [ForeignKey("TenantId")]
    public Tenant Tenant { get; set; } = null!;
}
