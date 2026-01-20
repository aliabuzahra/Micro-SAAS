'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { useForm } from 'react-hook-form'
import { useAuth } from '@/contexts/AuthContext'
import { matchesAPI } from '@/lib/api'
import Navbar from '@/components/Navbar'

interface MatchForm {
  city: string
  lat: string
  lng: string
  date_time: string
  required_players: number
  venue_id?: number
}

export default function CreateMatchPage() {
  const { user, loading: authLoading } = useAuth()
  const router = useRouter()
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit, formState: { errors } } = useForm<MatchForm>({
    defaultValues: {
      required_players: 10,
    },
  })

  if (authLoading) {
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
    router.push('/login')
    return null
  }

  const onSubmit = async (data: MatchForm) => {
    setError('')
    setLoading(true)
    try {
      await matchesAPI.create({
        city: data.city,
        location: {
          lat: parseFloat(data.lat),
          lng: parseFloat(data.lng),
        },
        date_time: data.date_time,
        required_players: data.required_players,
        venue_id: data.venue_id || undefined,
      })
      router.push('/matches')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create match')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-2xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <h1 className="text-3xl font-bold text-gray-900 mb-6">Create Match</h1>
          <form onSubmit={handleSubmit(onSubmit)} className="bg-white shadow rounded-lg p-6 space-y-6">
            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}

            <div>
              <label htmlFor="city" className="block text-sm font-medium text-gray-700">
                City *
              </label>
              <input
                {...register('city', { required: 'City is required' })}
                type="text"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                placeholder="City"
              />
              {errors.city && (
                <p className="mt-1 text-sm text-red-600">{errors.city.message}</p>
              )}
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label htmlFor="lat" className="block text-sm font-medium text-gray-700">
                  Latitude *
                </label>
                <input
                  {...register('lat', { required: 'Latitude is required' })}
                  type="number"
                  step="any"
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                  placeholder="51.5074"
                />
                {errors.lat && (
                  <p className="mt-1 text-sm text-red-600">{errors.lat.message}</p>
                )}
              </div>
              <div>
                <label htmlFor="lng" className="block text-sm font-medium text-gray-700">
                  Longitude *
                </label>
                <input
                  {...register('lng', { required: 'Longitude is required' })}
                  type="number"
                  step="any"
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                  placeholder="-0.1278"
                />
                {errors.lng && (
                  <p className="mt-1 text-sm text-red-600">{errors.lng.message}</p>
                )}
              </div>
            </div>

            <div>
              <label htmlFor="date_time" className="block text-sm font-medium text-gray-700">
                Date & Time *
              </label>
              <input
                {...register('date_time', { required: 'Date and time is required' })}
                type="datetime-local"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
              {errors.date_time && (
                <p className="mt-1 text-sm text-red-600">{errors.date_time.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="required_players" className="block text-sm font-medium text-gray-700">
                Required Players *
              </label>
              <input
                {...register('required_players', {
                  required: 'Required players is required',
                  min: 2,
                  valueAsNumber: true,
                })}
                type="number"
                min="2"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
              />
              {errors.required_players && (
                <p className="mt-1 text-sm text-red-600">{errors.required_players.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="venue_id" className="block text-sm font-medium text-gray-700">
                Venue ID (Optional)
              </label>
              <input
                {...register('venue_id', { valueAsNumber: true })}
                type="number"
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                placeholder="Leave empty if no venue"
              />
            </div>

            <div className="flex justify-end space-x-4">
              <button
                type="button"
                onClick={() => router.back()}
                className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50"
              >
                {loading ? 'Creating...' : 'Create Match'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

