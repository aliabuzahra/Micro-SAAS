using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Models;
using PlatformCore.DTOs.Auth;
using PlatformCore.Core.Security;

namespace PlatformCore.Services;

/// <summary>
/// Service for authentication operations.
/// </summary>
public class AuthService : IAuthService
{
    private readonly PlatformDbContext _context;

    public AuthService(PlatformDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Register a new platform user.
    /// </summary>
    public async Task<PlatformUser> RegisterUserAsync(RegisterRequestDto dto)
    {
        // Check if user exists (within tenant)
        var existing = await _context.PlatformUsers
            .FirstOrDefaultAsync(u => u.Email == dto.Email && u.TenantId == dto.TenantId);

        if (existing != null)
        {
            throw new InvalidOperationException("Email already registered for this tenant");
        }

        // Verify tenant exists
        var tenant = await _context.Tenants
            .FirstOrDefaultAsync(t => t.Id == dto.TenantId);

        if (tenant == null)
        {
            throw new KeyNotFoundException("Tenant not found");
        }

        var hashedPassword = PasswordHasher.HashPassword(dto.Password);

        var user = new PlatformUser
        {
            TenantId = dto.TenantId,
            Email = dto.Email,
            PasswordHash = hashedPassword,
            Name = dto.Name,
            CreatedAt = DateTime.UtcNow
        };

        _context.PlatformUsers.Add(user);
        await _context.SaveChangesAsync();

        return user;
    }

    /// <summary>
    /// Verify user credentials.
    /// </summary>
    public async Task<PlatformUser?> VerifyCredentialsAsync(string email, string password, int tenantId)
    {
        var user = await _context.PlatformUsers
            .FirstOrDefaultAsync(u => u.Email == email && u.TenantId == tenantId);

        if (user == null)
        {
            return null;
        }

        if (!PasswordHasher.VerifyPassword(password, user.PasswordHash))
        {
            return null;
        }

        // Update last login
        user.LastLoginAt = DateTime.UtcNow;
        await _context.SaveChangesAsync();

        return user;
    }

    /// <summary>
    /// Get user by ID (within tenant).
    /// </summary>
    public async Task<PlatformUser?> GetUserByIdAsync(int userId, int tenantId)
    {
        return await _context.PlatformUsers
            .FirstOrDefaultAsync(u => u.Id == userId && u.TenantId == tenantId);
    }
}
