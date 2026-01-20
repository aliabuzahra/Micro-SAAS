'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { venuesAPI } from '@/lib/api'
import Navbar from '@/components/Navbar'

interface Venue {
  id: number
  name: string
  city: string
  location: { lat: number; lng: number }
  is_active: boolean
}

interface VenueStats {
  venue_id: number
  venue_name: string
  total_matches: number
  total_players: number
  peak_times: Array<{ hour: number; count: number }>
}

export default function VenueDashboardPage() {
  const params = useParams()
  const venueId = parseInt(params.id as string)
  const [venue, setVenue] = useState<Venue | null>(null)
  const [stats, setStats] = useState<VenueStats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadVenue()
    loadStats()
  }, [venueId])

  const loadVenue = async () => {
    try {
      const data = await venuesAPI.get(venueId)
      setVenue(data)
    } catch (error) {
      console.error('Failed to load venue:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadStats = async () => {
    try {
      const data = await venuesAPI.getStats(venueId)
      setStats(data)
    } catch (error) {
      console.error('Failed to load stats:', error)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    )
  }

  if (!venue) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
          <div className="px-4 py-6 sm:px-0">
            <p className="text-red-600">Venue not found</p>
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
          <div className="bg-white shadow rounded-lg p-6 mb-6">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">{venue.name}</h1>
            <p className="text-lg text-gray-600">{venue.city}</p>
            <p className="text-sm text-gray-500 mt-2">
              Location: {venue.location.lat.toFixed(4)}, {venue.location.lng.toFixed(4)}
            </p>
            <span
              className={`inline-block mt-4 px-3 py-1 rounded-full text-sm font-medium ${
                venue.is_active
                  ? 'bg-green-100 text-green-800'
                  : 'bg-gray-100 text-gray-800'
              }`}
            >
              {venue.is_active ? 'Active' : 'Inactive'}
            </span>
          </div>

          {stats && (
            <div className="bg-white shadow rounded-lg p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Statistics</h2>

              <div className="grid grid-cols-3 gap-6 mb-8">
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <p className="text-3xl font-bold text-primary-600">
                    {stats.total_matches}
                  </p>
                  <p className="text-sm text-gray-600 mt-2">Total Matches</p>
                </div>
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <p className="text-3xl font-bold text-primary-600">
                    {stats.total_players}
                  </p>
                  <p className="text-sm text-gray-600 mt-2">Total Players</p>
                </div>
                <div className="text-center p-4 bg-gray-50 rounded-lg">
                  <p className="text-3xl font-bold text-primary-600">
                    {stats.peak_times.length > 0
                      ? Math.max(...stats.peak_times.map((pt) => pt.count))
                      : 0}
                  </p>
                  <p className="text-sm text-gray-600 mt-2">Peak Hour Matches</p>
                </div>
              </div>

              {stats.peak_times.length > 0 && (
                <div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-4">Peak Times</h3>
                  <div className="space-y-2">
                    {stats.peak_times
                      .sort((a, b) => b.count - a.count)
                      .map((peakTime) => (
                        <div key={peakTime.hour} className="flex items-center">
                          <div className="w-20 text-sm text-gray-600">
                            {peakTime.hour}:00
                          </div>
                          <div className="flex-1 bg-gray-200 rounded-full h-6 mr-4">
                            <div
                              className="bg-primary-600 h-6 rounded-full flex items-center justify-center text-white text-xs font-medium"
                              style={{
                                width: `${
                                  (peakTime.count /
                                    Math.max(...stats.peak_times.map((pt) => pt.count))) *
                                  100
                                }%`,
                              }}
                            >
                              {peakTime.count} matches
                            </div>
                          </div>
                        </div>
                      ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

