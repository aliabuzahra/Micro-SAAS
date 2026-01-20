using Microsoft.EntityFrameworkCore;
using PlatformCore.Data;
using PlatformCore.Services;
using UnifiedPlatform.Applications.Queues.Models;

namespace UnifiedPlatform.Applications.Queues.Services;

/// <summary>
/// Queues application Queue Service - integrated with platform core.
/// </summary>
public class QQueueService
{
    private readonly PlatformDbContext _context;
    private readonly ISubscriptionService _subscriptionService;
    private readonly IUsageTrackingService _usageService;

    public QQueueService(
        PlatformDbContext context,
        ISubscriptionService subscriptionService,
        IUsageTrackingService usageService)
    {
        _context = context;
        _subscriptionService = subscriptionService;
        _usageService = usageService;
    }

    /// <summary>
    /// Create a new queue (with subscription and usage tracking).
    /// </summary>
    public async Task<QQueue> CreateQueueAsync(string name, int tenantId, int? ttlSeconds = null)
    {
        // Check subscription limits
        var currentQueues = await _context.QQueues
            .CountAsync(q => q.TenantId == tenantId);

        var canCreate = await _subscriptionService.CheckPlanLimitAsync(
            tenantId, "queues_per_tenant", currentQueues);

        if (!canCreate)
        {
            throw new InvalidOperationException("Plan limit exceeded: queues_per_tenant");
        }

        var queue = new QQueue
        {
            TenantId = tenantId,
            Name = name,
            TtlSeconds = ttlSeconds,
            IsPaused = false,
            CreatedAt = DateTime.UtcNow
        };

        _context.QQueues.Add(queue);
        await _context.SaveChangesAsync();

        // Track usage
        await _usageService.TrackUsageAsync(
            tenantId, "queues", "queue_created", 1);

        return queue;
    }

    /// <summary>
    /// Get queue by ID (within tenant).
    /// </summary>
    public async Task<QQueue?> GetQueueByIdAsync(int queueId, int tenantId)
    {
        return await _context.QQueues
            .Include(q => q.Entries)
            .FirstOrDefaultAsync(q => q.Id == queueId && q.TenantId == tenantId);
    }

    /// <summary>
    /// List queues (within tenant).
    /// </summary>
    public async Task<List<QQueue>> ListQueuesAsync(int tenantId)
    {
        return await _context.QQueues
            .Where(q => q.TenantId == tenantId)
            .OrderBy(q => q.CreatedAt)
            .ToListAsync();
    }
}
