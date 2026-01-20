using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Models;
using PlatformCore.DTOs.Tenant;

namespace PlatformCore.Services;

/// <summary>
/// Service for tenant management operations.
/// </summary>
public class TenantService : ITenantService
{
    private readonly PlatformDbContext _context;

    public TenantService(PlatformDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Create a new tenant.
    /// </summary>
    public async Task<Tenant> CreateTenantAsync(TenantCreateDto dto)
    {
        // Check if tenant name already exists
        var existing = await _context.Tenants
            .FirstOrDefaultAsync(t => t.Name == dto.Name);

        if (existing != null)
        {
            throw new InvalidOperationException("Tenant name already exists");
        }

        var apiKey = Tenant.GenerateApiKey();

        var tenant = new Tenant
        {
            Name = dto.Name,
            ApiKey = apiKey,
            CreatedAt = DateTime.UtcNow
        };

        _context.Tenants.Add(tenant);
        await _context.SaveChangesAsync();

        // Create default FREE subscription
        var subscription = new Subscription
        {
            TenantId = tenant.Id,
            PlanType = SubscriptionPlan.Free,
            Status = SubscriptionStatus.Active,
            CurrentPeriodStart = DateTime.UtcNow,
            CurrentPeriodEnd = DateTime.UtcNow.AddYears(1), // Free plan: 1 year
            CreatedAt = DateTime.UtcNow
        };

        _context.Subscriptions.Add(subscription);
        await _context.SaveChangesAsync();

        return tenant;
    }

    /// <summary>
    /// Get tenant by ID.
    /// </summary>
    public async Task<Tenant?> GetTenantByIdAsync(int tenantId)
    {
        return await _context.Tenants
            .FirstOrDefaultAsync(t => t.Id == tenantId);
    }

    /// <summary>
    /// Get tenant by API key.
    /// </summary>
    public async Task<Tenant?> GetTenantByApiKeyAsync(string apiKey)
    {
        return await _context.Tenants
            .FirstOrDefaultAsync(t => t.ApiKey == apiKey);
    }

    /// <summary>
    /// Get tenant response DTO.
    /// </summary>
    public async Task<TenantResponseDto> GetTenantResponseAsync(int tenantId)
    {
        var tenant = await GetTenantByIdAsync(tenantId);
        if (tenant == null)
        {
            throw new KeyNotFoundException("Tenant not found");
        }

        return new TenantResponseDto
        {
            Id = tenant.Id,
            Name = tenant.Name,
            ApiKey = tenant.ApiKey,
            CreatedAt = tenant.CreatedAt
        };
    }

    /// <summary>
    /// Generate a new API key for tenant.
    /// </summary>
    public async Task<string> GenerateApiKeyAsync(int tenantId)
    {
        var tenant = await GetTenantByIdAsync(tenantId);
        if (tenant == null)
        {
            throw new KeyNotFoundException("Tenant not found");
        }

        var newApiKey = Tenant.GenerateApiKey();
        tenant.ApiKey = newApiKey;
        tenant.UpdatedAt = DateTime.UtcNow;

        await _context.SaveChangesAsync();

        return newApiKey;
    }
}
