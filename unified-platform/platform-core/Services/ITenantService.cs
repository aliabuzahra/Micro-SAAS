using PlatformCore.DTOs.Tenant;
using PlatformCore.Models;

namespace PlatformCore.Services;

/// <summary>
/// Interface for tenant service operations.
/// </summary>
public interface ITenantService
{
    Task<Tenant> CreateTenantAsync(TenantCreateDto dto);
    Task<Tenant?> GetTenantByIdAsync(int tenantId);
    Task<Tenant?> GetTenantByApiKeyAsync(string apiKey);
    Task<TenantResponseDto> GetTenantResponseAsync(int tenantId);
    Task<string> GenerateApiKeyAsync(int tenantId);
}
