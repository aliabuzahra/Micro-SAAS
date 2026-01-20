using FootballPlayers.Api.DTOs.Auth;
using FootballPlayers.Api.DTOs.User;
using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Interface for user service operations.
/// </summary>
public interface IUserService
{
    Task<User> CreateUserAsync(RegisterRequest request, int tenantId);
    Task<User?> GetUserByEmailAsync(string email, int tenantId);
    Task<User?> GetUserByIdAsync(int userId, int tenantId);
    Task<User?> VerifyUserCredentialsAsync(string email, string password, int tenantId);
    Task<UserResponseDto> GetUserResponseAsync(int userId, int tenantId);
}
