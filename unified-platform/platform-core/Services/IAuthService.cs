using PlatformCore.DTOs.Auth;
using PlatformCore.Models;

namespace PlatformCore.Services;

/// <summary>
/// Interface for authentication service operations.
/// </summary>
public interface IAuthService
{
    Task<PlatformUser> RegisterUserAsync(RegisterRequestDto dto);
    Task<PlatformUser?> VerifyCredentialsAsync(string email, string password, int tenantId);
    Task<PlatformUser?> GetUserByIdAsync(int userId, int tenantId);
}
