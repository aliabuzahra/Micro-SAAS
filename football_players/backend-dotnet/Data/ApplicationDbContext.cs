using Microsoft.EntityFrameworkCore;
using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.Data;

/// <summary>
/// Entity Framework Core DbContext for the application.
/// </summary>
public class ApplicationDbContext : DbContext
{
    public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
        : base(options)
    {
    }

    public DbSet<Tenant> Tenants { get; set; }
    public DbSet<User> Users { get; set; }
    public DbSet<Match> Matches { get; set; }
    public DbSet<MatchPlayer> MatchPlayers { get; set; }
    public DbSet<Rating> Ratings { get; set; }
    public DbSet<Venue> Venues { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Tenant configuration
        modelBuilder.Entity<Tenant>(entity =>
        {
            entity.HasIndex(e => e.Name).IsUnique();
            entity.HasIndex(e => e.ApiKey).IsUnique();
        });

        // User configuration - Email unique per tenant
        modelBuilder.Entity<User>(entity =>
        {
            entity.HasIndex(e => new { e.Email, e.TenantId }).IsUnique();
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.Email);
        });

        // Match configuration
        modelBuilder.Entity<Match>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.CreatorId);
            entity.Property(e => e.Status)
                  .HasConversion<string>();
        });

        // MatchPlayer composite key
        modelBuilder.Entity<MatchPlayer>(entity =>
        {
            entity.HasKey(e => new { e.MatchId, e.UserId });
        });

        // Rating configuration
        modelBuilder.Entity<Rating>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.HasCheckConstraint("CK_Rating_Stars", "[Stars] >= 1 AND [Stars] <= 5");
        });

        // Venue configuration
        modelBuilder.Entity<Venue>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
        });
    }
}
