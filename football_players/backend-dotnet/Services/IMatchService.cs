using FootballPlayers.Api.DTOs.Match;
using FootballPlayers.Api.Models;

namespace FootballPlayers.Api.Services;

/// <summary>
/// Interface for match service operations.
/// </summary>
public interface IMatchService
{
    Task<Match> CreateMatchAsync(MatchCreateDto dto, int creatorId, int tenantId);
    Task<Match?> GetMatchByIdAsync(int matchId, int tenantId);
    Task<List<Match>> ListMatchesAsync(int tenantId, string? city = null);
    Task<MatchPlayer> JoinMatchAsync(int matchId, int userId, int tenantId);
    Task<Match> CompleteMatchAsync(int matchId, int creatorId, int tenantId);
    Task<MatchResponseDto> ToResponseDtoAsync(Match match, int tenantId);
}
