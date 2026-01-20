'use client'

import { useEffect, useState } from 'react'
import { useRouter, useParams } from 'next/navigation'
import Link from 'next/link'
import { useAuth } from '@/contexts/AuthContext'
import { matchesAPI, ratingsAPI } from '@/lib/api'
import Navbar from '@/components/Navbar'
import { format } from 'date-fns'

interface Match {
  id: number
  creator_id: number
  creator_name: string
  venue_id?: number
  venue_name?: string
  city: string
  location: { lat: number; lng: number }
  date_time: string
  required_players: number
  status: string
  current_players: number
  players: Array<{ user_id: number; name: string; joined_at: string }>
  created_at: string
}

export default function MatchDetailPage() {
  const { user, loading: authLoading } = useAuth()
  const router = useRouter()
  const params = useParams()
  const matchId = parseInt(params.id as string)
  const [match, setMatch] = useState<Match | null>(null)
  const [loading, setLoading] = useState(true)
  const [actionLoading, setActionLoading] = useState(false)
  const [error, setError] = useState('')
  const [ratingPlayer, setRatingPlayer] = useState<number | null>(null)
  const [ratingStars, setRatingStars] = useState(0)
  const [ratingLoading, setRatingLoading] = useState(false)

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/login')
      return
    }
    loadMatch()
  }, [authLoading, user, matchId])

  const loadMatch = async () => {
    try {
      setLoading(true)
      const data = await matchesAPI.get(matchId)
      setMatch(data)
    } catch (error: any) {
      setError(error.response?.data?.detail || 'Failed to load match')
    } finally {
      setLoading(false)
    }
  }

  const handleJoin = async () => {
    if (!user) return
    setActionLoading(true)
    setError('')
    try {
      const updatedMatch = await matchesAPI.join(matchId)
      setMatch(updatedMatch)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to join match')
    } finally {
      setActionLoading(false)
    }
  }

  const handleComplete = async () => {
    if (!user || !match) return
    setActionLoading(true)
    setError('')
    try {
      const updatedMatch = await matchesAPI.complete(matchId)
      setMatch(updatedMatch)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to complete match')
    } finally {
      setActionLoading(false)
    }
  }

  const handleRate = async (toUserId: number) => {
    if (!user || !match || ratingStars === 0) return
    setRatingLoading(true)
    setError('')
    try {
      await ratingsAPI.create({
        match_id: matchId,
        to_user_id: toUserId,
        stars: ratingStars,
      })
      setRatingPlayer(null)
      setRatingStars(0)
      // Reload match to show updated data
      loadMatch()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to rate player')
    } finally {
      setRatingLoading(false)
    }
  }

  const canRate = match && match.status === 'COMPLETED' && isJoined && user
  const playersToRate = match && user
    ? match.players.filter((p) => p.user_id !== user.id)
    : []

  const isJoined = match && user && match.players.some((p) => p.user_id === user.id)
  const isCreator = match && user && match.creator_id === user.id
  const canJoin = match && match.status === 'OPEN' && !isJoined && user
  const canComplete = match && isCreator && match.status !== 'COMPLETED'

  if (authLoading || loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    )
  }

  if (!match) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
          <div className="px-4 py-6 sm:px-0">
            <p className="text-red-600">{error || 'Match not found'}</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="bg-white shadow rounded-lg p-6">
            {error && (
              <div className="mb-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}

            <div className="flex justify-between items-start mb-6">
              <div>
                <h1 className="text-3xl font-bold text-gray-900">{match.city}</h1>
                {match.venue_name && (
                  <p className="text-lg text-gray-600 mt-1">{match.venue_name}</p>
                )}
              </div>
              <span
                className={`px-3 py-1 rounded-full text-sm font-medium ${
                  match.status === 'OPEN'
                    ? 'bg-green-100 text-green-800'
                    : match.status === 'FULL'
                    ? 'bg-yellow-100 text-yellow-800'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                {match.status}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-6 mb-6">
              <div>
                <p className="text-sm text-gray-500">Date & Time</p>
                <p className="text-lg font-medium">
                  {format(new Date(match.date_time), 'PPp')}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Players</p>
                <p className="text-lg font-medium">
                  {match.current_players}/{match.required_players}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Location</p>
                <p className="text-lg font-medium">
                  {match.location.lat.toFixed(4)}, {match.location.lng.toFixed(4)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Creator</p>
                <p className="text-lg font-medium">{match.creator_name}</p>
              </div>
            </div>

            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-3">Players</h2>
              <div className="space-y-2">
                {match.players.map((player) => (
                  <div
                    key={player.user_id}
                    className="flex justify-between items-center p-3 bg-gray-50 rounded"
                  >
                    <div>
                      <Link
                        href={`/users/${player.user_id}`}
                        className="font-medium text-primary-600 hover:text-primary-700"
                      >
                        {player.name}
                      </Link>
                      {player.user_id === match.creator_id && (
                        <span className="ml-2 text-xs text-gray-500">(Creator)</span>
                      )}
                    </div>
                    <span className="text-sm text-gray-500">
                      {format(new Date(player.joined_at), 'PPp')}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="flex space-x-4">
              {canJoin && (
                <button
                  onClick={handleJoin}
                  disabled={actionLoading}
                  className="bg-primary-600 hover:bg-primary-700 text-white px-6 py-2 rounded-md font-medium disabled:opacity-50"
                >
                  {actionLoading ? 'Joining...' : 'Join Match'}
                </button>
              )}
              {canComplete && (
                <button
                  onClick={handleComplete}
                  disabled={actionLoading}
                  className="bg-green-600 hover:bg-green-700 text-white px-6 py-2 rounded-md font-medium disabled:opacity-50"
                >
                  {actionLoading ? 'Completing...' : 'Mark as Completed'}
                </button>
              )}
              {isJoined && !isCreator && match.status !== 'COMPLETED' && (
                <p className="text-gray-600 py-2">You are participating in this match</p>
              )}
            </div>

            {canRate && playersToRate.length > 0 && (
              <div className="mt-8 border-t pt-6">
                <h2 className="text-xl font-semibold mb-4">Rate Players</h2>
                <div className="space-y-4">
                  {playersToRate.map((player) => (
                    <div
                      key={player.user_id}
                      className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
                    >
                      <div>
                        <Link
                          href={`/users/${player.user_id}`}
                          className="font-medium text-primary-600 hover:text-primary-700"
                        >
                          {player.name}
                        </Link>
                      </div>
                      {ratingPlayer === player.user_id ? (
                        <div className="flex items-center space-x-2">
                          <div className="flex space-x-1">
                            {[1, 2, 3, 4, 5].map((star) => (
                              <button
                                key={star}
                                onClick={() => setRatingStars(star)}
                                className={`text-2xl ${
                                  star <= ratingStars
                                    ? 'text-yellow-400'
                                    : 'text-gray-300'
                                }`}
                              >
                                ⭐
                              </button>
                            ))}
                          </div>
                          <button
                            onClick={() => handleRate(player.user_id)}
                            disabled={ratingLoading || ratingStars === 0}
                            className="ml-4 bg-primary-600 hover:bg-primary-700 text-white px-4 py-1 rounded text-sm disabled:opacity-50"
                          >
                            {ratingLoading ? 'Rating...' : 'Submit'}
                          </button>
                          <button
                            onClick={() => {
                              setRatingPlayer(null)
                              setRatingStars(0)
                            }}
                            className="ml-2 text-gray-600 hover:text-gray-800 text-sm"
                          >
                            Cancel
                          </button>
                        </div>
                      ) : (
                        <button
                          onClick={() => setRatingPlayer(player.user_id)}
                          className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                        >
                          Rate Player
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

