using System.ComponentModel.DataAnnotations;

namespace PlatformCore.DTOs.Tenant;

/// <summary>
/// Request DTO for creating a tenant.
/// </summary>
public class TenantCreateDto
{
    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;
}
