using Microsoft.EntityFrameworkCore;
using FootballPlayers.Api.Data;
using FootballPlayers.Api.Models;
using FootballPlayers.Api.DTOs.Auth;
using FootballPlayers.Api.DTOs.User;
using FootballPlayers.Api.Core.Security;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Service for user-related business logic.
/// </summary>
public class UserService : IUserService
{
    private readonly ApplicationDbContext _context;

    public UserService(ApplicationDbContext context)
    {
        _context = context;
    }

    /// <summary>
    /// Create a new user.
    /// </summary>
    public async Task<User> CreateUserAsync(RegisterRequest request, int tenantId)
    {
        // Check if user exists (within tenant)
        var existingUser = await _context.Users
            .FirstOrDefaultAsync(u => u.Email == request.Email && u.TenantId == tenantId);

        if (existingUser != null)
        {
            throw new InvalidOperationException("Email already registered");
        }

        // Create user
        var hashedPassword = PasswordHasher.HashPassword(request.Password);
        var user = new User
        {
            TenantId = tenantId,
            Name = request.Name,
            Email = request.Email,
            City = request.City,
            PasswordHash = hashedPassword,
            CreatedAt = DateTime.UtcNow
        };

        _context.Users.Add(user);
        await _context.SaveChangesAsync();

        return user;
    }

    /// <summary>
    /// Get user by email (within tenant).
    /// </summary>
    public async Task<User?> GetUserByEmailAsync(string email, int tenantId)
    {
        return await _context.Users
            .FirstOrDefaultAsync(u => u.Email == email && u.TenantId == tenantId);
    }

    /// <summary>
    /// Get user by ID (within tenant).
    /// </summary>
    public async Task<User?> GetUserByIdAsync(int userId, int tenantId)
    {
        return await _context.Users
            .FirstOrDefaultAsync(u => u.Id == userId && u.TenantId == tenantId);
    }

    /// <summary>
    /// Verify user credentials (within tenant).
    /// </summary>
    public async Task<User?> VerifyUserCredentialsAsync(string email, string password, int tenantId)
    {
        var user = await GetUserByEmailAsync(email, tenantId);
        if (user == null)
        {
            return null;
        }

        if (!PasswordHasher.VerifyPassword(password, user.PasswordHash))
        {
            return null;
        }

        return user;
    }

    /// <summary>
    /// Get user response DTO.
    /// </summary>
    public async Task<UserResponseDto> GetUserResponseAsync(int userId, int tenantId)
    {
        var user = await GetUserByIdAsync(userId, tenantId);
        if (user == null)
        {
            throw new KeyNotFoundException("User not found");
        }

        return new UserResponseDto
        {
            Id = user.Id,
            Name = user.Name,
            Email = user.Email,
            City = user.City,
            AvgRating = user.AvgRating,
            MatchesCount = user.MatchesCount,
            CreatedAt = user.CreatedAt
        };
    }
}
