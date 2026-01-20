using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace FootballPlayers.Api.Models;

/// <summary>
/// Tenant model for multi-tenant architecture.
/// Each tenant represents a separate organization/customer using the platform.
/// All data is isolated by tenant_id.
/// </summary>
public class Tenant
{
    [Key]
    public int Id { get; set; }

    [Required]
    [MaxLength(255)]
    public string Name { get; set; } = string.Empty;

    [Required]
    [MaxLength(255)]
    public string ApiKey { get; set; } = string.Empty;

    [Required]
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime? UpdatedAt { get; set; }

    // Navigation properties
    public ICollection<User> Users { get; set; } = new List<User>();
    public ICollection<Match> Matches { get; set; } = new List<Match>();
    public ICollection<Rating> Ratings { get; set; } = new List<Rating>();
    public ICollection<Venue> Venues { get; set; } = new List<Venue>();

    /// <summary>
    /// Generate a secure API key for the tenant.
    /// </summary>
    public static string GenerateApiKey()
    {
        return Convert.ToBase64String(System.Security.Cryptography.RandomNumberGenerator.GetBytes(32));
    }
}
