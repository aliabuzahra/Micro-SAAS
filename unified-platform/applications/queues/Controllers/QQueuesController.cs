using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using UnifiedPlatform.Applications.Queues.Services;
using PlatformCore.Core.Security;
using System.Security.Claims;

namespace UnifiedPlatform.Applications.Queues.Controllers;

/// <summary>
/// Queues application Queues controller - integrated with platform core.
/// </summary>
[ApiController]
[Route("api/v1/applications/queues/queues")]
[Authorize]
public class QQueuesController : ControllerBase
{
    private readonly QQueueService _queueService;
    private readonly ILogger<QQueuesController> _logger;

    public QQueuesController(
        QQueueService queueService,
        ILogger<QQueuesController> logger)
    {
        _queueService = queueService;
        _logger = logger;
    }

    /// <summary>
    /// Create a new queue.
    /// </summary>
    [HttpPost]
    [ProducesResponseType(StatusCodes.Status201Created)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult> CreateQueue([FromBody] QQueueCreateDto dto)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        try
        {
            var queue = await _queueService.CreateQueueAsync(dto.Name, tenantId, dto.TtlSeconds);
            return CreatedAtAction(nameof(GetQueue), new { queueId = queue.Id }, queue);
        }
        catch (InvalidOperationException ex)
        {
            return BadRequest(new { detail = ex.Message });
        }
    }

    /// <summary>
    /// Get queue by ID.
    /// </summary>
    [HttpGet("{queueId}")]
    [ProducesResponseType(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<ActionResult> GetQueue(int queueId)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        var queue = await _queueService.GetQueueByIdAsync(queueId, tenantId);
        if (queue == null)
        {
            return NotFound(new { detail = "Queue not found" });
        }

        return Ok(queue);
    }

    /// <summary>
    /// List queues.
    /// </summary>
    [HttpGet]
    [ProducesResponseType(StatusCodes.Status200OK)]
    public async Task<ActionResult> ListQueues()
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User) ?? throw new UnauthorizedAccessException("Tenant not found");

        var queues = await _queueService.ListQueuesAsync(tenantId);
        return Ok(queues);
    }
}

public class QQueueCreateDto
{
    public string Name { get; set; } = string.Empty;
    public int? TtlSeconds { get; set; }
}
