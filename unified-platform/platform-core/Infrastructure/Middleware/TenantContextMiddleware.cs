using PlatformCore.Core.Security;
using System.Security.Claims;

namespace PlatformCore.Infrastructure.Middleware;

/// <summary>
/// Middleware to extract and validate tenant context from JWT token.
/// </summary>
public class TenantContextMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<TenantContextMiddleware> _logger;

    public TenantContextMiddleware(RequestDelegate next, ILogger<TenantContextMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        // Extract tenant from JWT claims if authenticated
        if (context.User.Identity?.IsAuthenticated == true)
        {
            var tenantId = JwtService.GetTenantIdFromClaims(context.User);
            
            if (tenantId.HasValue)
            {
                // Add tenant_id to HttpContext.Items for easy access
                context.Items["TenantId"] = tenantId.Value;
                
                _logger.LogDebug("Tenant context extracted: TenantId={TenantId}", tenantId.Value);
            }
            else
            {
                _logger.LogWarning("Authenticated user but no tenant_id in claims");
            }
        }

        await _next(context);
    }
}

/// <summary>
/// Extension method to register tenant context middleware.
/// </summary>
public static class TenantContextMiddlewareExtensions
{
    public static IApplicationBuilder UseTenantContext(this IApplicationBuilder builder)
    {
        return builder.UseMiddleware<TenantContextMiddleware>();
    }
}
