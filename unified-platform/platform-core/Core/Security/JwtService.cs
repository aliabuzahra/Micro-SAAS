using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using Microsoft.IdentityModel.Tokens;
using PlatformCore.Models;

namespace PlatformCore.Core.Security;

/// <summary>
/// Service for JWT token generation and validation.
/// </summary>
public class JwtService
{
    private readonly string _secretKey;
    private readonly string _issuer;
    private readonly string _audience;
    private readonly int _expirationMinutes;

    public JwtService(IConfiguration configuration)
    {
        var jwtSettings = configuration.GetSection("JwtSettings");
        _secretKey = jwtSettings["SecretKey"] ?? throw new InvalidOperationException("JWT SecretKey not configured");
        _issuer = jwtSettings["Issuer"] ?? "UnifiedPlatformApi";
        _audience = jwtSettings["Audience"] ?? "UnifiedPlatformApi";
        _expirationMinutes = int.Parse(jwtSettings["ExpirationMinutes"] ?? "30");
    }

    /// <summary>
    /// Generate a JWT token for a platform user.
    /// </summary>
    public string GenerateToken(PlatformUser user, Tenant tenant)
    {
        var claims = new[]
        {
            new Claim(ClaimTypes.NameIdentifier, user.Id.ToString()),
            new Claim(ClaimTypes.Email, user.Email),
            new Claim("tenant_id", tenant.Id.ToString()),
            new Claim("tenant_name", tenant.Name),
            new Claim(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString())
        };

        var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(_secretKey));
        var credentials = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

        var token = new JwtSecurityToken(
            issuer: _issuer,
            audience: _audience,
            claims: claims,
            expires: DateTime.UtcNow.AddMinutes(_expirationMinutes),
            signingCredentials: credentials
        );

        return new JwtSecurityTokenHandler().WriteToken(token);
    }

    /// <summary>
    /// Get tenant ID from JWT token claims.
    /// </summary>
    public static int? GetTenantIdFromClaims(ClaimsPrincipal claimsPrincipal)
    {
        var tenantIdClaim = claimsPrincipal.FindFirst("tenant_id");
        if (tenantIdClaim != null && int.TryParse(tenantIdClaim.Value, out var tenantId))
        {
            return tenantId;
        }
        return null;
    }
}
