using Microsoft.EntityFrameworkCore;
using PlatformCore.Models;
using PlatformCore.Applications.FootballPlayers.Models;
using PlatformCore.Applications.Queues.Models;

namespace PlatformCore.Data;

/// <summary>
/// Entity Framework Core DbContext for the unified platform.
/// Contains shared platform tables and application-specific tables.
/// </summary>
public class PlatformDbContext : DbContext
{
    public PlatformDbContext(DbContextOptions<PlatformDbContext> options)
        : base(options)
    {
    }

    // Platform Core Tables (Shared)
    public DbSet<Tenant> Tenants { get; set; }
    public DbSet<PlatformUser> PlatformUsers { get; set; }
    public DbSet<Subscription> Subscriptions { get; set; }
    public DbSet<UsageTracking> UsageTracking { get; set; }
    public DbSet<Invoice> Invoices { get; set; }
    public DbSet<ApiKey> ApiKeys { get; set; }

    // Application-Specific Tables (Namespaced)
    // Football Players
    public DbSet<FpMatch> FpMatches { get; set; }
    public DbSet<FpMatchPlayer> FpMatchPlayers { get; set; }
    public DbSet<FpRating> FpRatings { get; set; }
    public DbSet<FpVenue> FpVenues { get; set; }

    // Queues
    public DbSet<QQueue> QQueues { get; set; }
    public DbSet<QQueueEntry> QQueueEntries { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Tenant configuration
        modelBuilder.Entity<Tenant>(entity =>
        {
            entity.HasIndex(e => e.Name).IsUnique();
            entity.HasIndex(e => e.ApiKey).IsUnique();
        });

        // Platform User configuration - Email unique per tenant
        modelBuilder.Entity<PlatformUser>(entity =>
        {
            entity.HasIndex(e => new { e.Email, e.TenantId }).IsUnique();
            entity.HasIndex(e => e.TenantId);
        });

        // Subscription configuration
        modelBuilder.Entity<Subscription>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.Property(e => e.PlanType).HasConversion<string>();
            entity.Property(e => e.Status).HasConversion<string>();
        });

        // Usage Tracking configuration
        modelBuilder.Entity<UsageTracking>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => new { e.TenantId, e.ApplicationName, e.MetricType });
        });

        // Invoice configuration
        modelBuilder.Entity<Invoice>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.Property(e => e.Status).HasConversion<string>();
        });

        // API Key configuration
        modelBuilder.Entity<ApiKey>(entity =>
        {
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.KeyHash);
        });

        // Football Players - Match configuration
        modelBuilder.Entity<FpMatch>(entity =>
        {
            entity.ToTable("fp_matches");
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.CreatorId);
            entity.Property(e => e.Status).HasConversion<string>();
        });

        // Football Players - MatchPlayer composite key
        modelBuilder.Entity<FpMatchPlayer>(entity =>
        {
            entity.ToTable("fp_match_players");
            entity.HasKey(e => new { e.MatchId, e.UserId });
        });

        // Football Players - Rating configuration
        modelBuilder.Entity<FpRating>(entity =>
        {
            entity.ToTable("fp_ratings");
            entity.HasIndex(e => e.TenantId);
            // Check constraint will be added in migration SQL
        });

        // Football Players - Venue configuration
        modelBuilder.Entity<FpVenue>(entity =>
        {
            entity.ToTable("fp_venues");
            entity.HasIndex(e => e.TenantId);
        });

        // Queues - Queue configuration
        modelBuilder.Entity<QQueue>(entity =>
        {
            entity.ToTable("q_queues");
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.Name);
        });

        // Queues - QueueEntry configuration
        modelBuilder.Entity<QQueueEntry>(entity =>
        {
            entity.ToTable("q_queue_entries");
            entity.HasIndex(e => e.QueueId);
            entity.HasIndex(e => e.TenantId);
            entity.HasIndex(e => e.State);
            entity.Property(e => e.State).HasConversion<string>();
        });
    }
}
