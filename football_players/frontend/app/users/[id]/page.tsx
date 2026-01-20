'use client'

import { useEffect, useState } from 'react'
import { useParams } from 'next/navigation'
import { usersAPI, ratingsAPI } from '@/lib/api'
import Navbar from '@/components/Navbar'
import { format } from 'date-fns'

interface User {
  id: number
  name: string
  email: string
  city: string
  avg_rating: number
  matches_count: number
  created_at: string
}

interface Rating {
  id: number
  match_id: number
  from_user_id: number
  from_user_name: string
  to_user_id: number
  to_user_name: string
  stars: number
  created_at: string
}

export default function UserProfilePage() {
  const params = useParams()
  const userId = parseInt(params.id as string)
  const [user, setUser] = useState<User | null>(null)
  const [ratings, setRatings] = useState<Rating[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadUser()
    loadRatings()
  }, [userId])

  const loadUser = async () => {
    try {
      const data = await usersAPI.get(userId)
      setUser(data)
    } catch (error) {
      console.error('Failed to load user:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadRatings = async () => {
    try {
      const data = await ratingsAPI.getUserRatings(userId)
      setRatings(data)
    } catch (error) {
      console.error('Failed to load ratings:', error)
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

  if (!user) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-4xl mx-auto py-6 sm:px-6 lg:px-8">
          <div className="px-4 py-6 sm:px-0">
            <p className="text-red-600">User not found</p>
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
            <div className="flex items-center justify-between mb-6">
              <div>
                <h1 className="text-3xl font-bold text-gray-900">{user.name}</h1>
                <p className="text-lg text-gray-600 mt-1">{user.city}</p>
              </div>
              <div className="text-right">
                <div className="text-4xl font-bold text-primary-600">
                  {user.avg_rating.toFixed(1)}⭐
                </div>
                <p className="text-sm text-gray-500">Average Rating</p>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-6">
              <div>
                <p className="text-sm text-gray-500">Matches Played</p>
                <p className="text-2xl font-semibold">{user.matches_count}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Total Ratings</p>
                <p className="text-2xl font-semibold">{ratings.length}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Member Since</p>
                <p className="text-lg font-medium">
                  {format(new Date(user.created_at), 'MMM yyyy')}
                </p>
              </div>
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Ratings Received</h2>
            {ratings.length === 0 ? (
              <p className="text-gray-500">No ratings yet</p>
            ) : (
              <div className="space-y-4">
                {ratings.map((rating) => (
                  <div
                    key={rating.id}
                    className="border-b border-gray-200 pb-4 last:border-0 last:pb-0"
                  >
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="font-medium text-gray-900">
                          From {rating.from_user_name}
                        </p>
                        <p className="text-sm text-gray-500">
                          {format(new Date(rating.created_at), 'PPp')}
                        </p>
                      </div>
                      <div className="text-2xl">
                        {'⭐'.repeat(rating.stars)}
                        <span className="text-gray-400">
                          {'⭐'.repeat(5 - rating.stars)}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

