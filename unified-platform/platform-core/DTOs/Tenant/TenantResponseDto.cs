namespace PlatformCore.DTOs.Tenant;

/// <summary>
/// Response DTO for tenant information.
/// </summary>
public class TenantResponseDto
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string ApiKey { get; set; } = string.Empty;
    public DateTime CreatedAt { get; set; }
}
