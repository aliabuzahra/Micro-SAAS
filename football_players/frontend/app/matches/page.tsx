'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useAuth } from '@/contexts/AuthContext'
import { matchesAPI } from '@/lib/api'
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

export default function MatchesPage() {
  const { user, loading: authLoading } = useAuth()
  const router = useRouter()
  const [matches, setMatches] = useState<Match[]>([])
  const [loading, setLoading] = useState(true)
  const [cityFilter, setCityFilter] = useState('')

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/login')
      return
    }
    loadMatches()
  }, [authLoading, user, cityFilter])

  const loadMatches = async () => {
    try {
      setLoading(true)
      const data = await matchesAPI.list(cityFilter || undefined)
      setMatches(data)
    } catch (error) {
      console.error('Failed to load matches:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'OPEN':
        return 'bg-green-100 text-green-800'
      case 'FULL':
        return 'bg-yellow-100 text-yellow-800'
      case 'COMPLETED':
        return 'bg-gray-100 text-gray-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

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

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold text-gray-900">Matches</h1>
            <Link
              href="/matches/create"
              className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-md text-sm font-medium"
            >
              Create Match
            </Link>
          </div>

          <div className="mb-4">
            <input
              type="text"
              placeholder="Filter by city..."
              value={cityFilter}
              onChange={(e) => setCityFilter(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-primary-500 focus:border-primary-500"
            />
          </div>

          {matches.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500">No matches found</p>
            </div>
          ) : (
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {matches.map((match) => (
                <Link
                  key={match.id}
                  href={`/matches/${match.id}`}
                  className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">
                        {match.city}
                      </h3>
                      {match.venue_name && (
                        <p className="text-sm text-gray-600">{match.venue_name}</p>
                      )}
                    </div>
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(
                        match.status
                      )}`}
                    >
                      {match.status}
                    </span>
                  </div>
                  <div className="space-y-2 text-sm text-gray-600">
                    <p>
                      <span className="font-medium">Date:</span>{' '}
                      {format(new Date(match.date_time), 'PPp')}
                    </p>
                    <p>
                      <span className="font-medium">Players:</span>{' '}
                      {match.current_players}/{match.required_players}
                    </p>
                    <p>
                      <span className="font-medium">Creator:</span> {match.creator_name}
                    </p>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

