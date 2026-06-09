import { useState, useEffect } from 'react'
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts'
import apiService from '../services/api'

export default function AnalyticsPage() {
  const [featureImportance, setFeatureImportance] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await apiService.getFeatureImportance()
        setFeatureImportance(data.features.slice(0, 10))
      } catch (err) {
        setError('Failed to load analytics data')
        console.error(err)
      } finally {
        setLoading(false)
      }
    }

    fetchData()
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <p className="text-gray-400">Loading analytics...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12 text-red-400">
        <p>{error}</p>
      </div>
    )
  }

  // Sample data for demonstration
  const scoreDistribution = [
    { name: '0-20%', value: 15 },
    { name: '20-40%', value: 25 },
    { name: '40-60%', value: 30 },
    { name: '60-80%', value: 20 },
    { name: '80-100%', value: 10 },
  ]

  const activityTrends = [
    { month: 'Jan', scores: 45 },
    { month: 'Feb', scores: 52 },
    { month: 'Mar', scores: 48 },
    { month: 'Apr', scores: 61 },
    { month: 'May', scores: 55 },
    { month: 'Jun', scores: 67 },
  ]

  const profileMetrics = [
    { name: 'Followers', value: 65 },
    { name: 'Repos', value: 72 },
    { name: 'Stars', value: 58 },
    { name: 'Activity', value: 78 },
    { name: 'Collab', value: 62 },
  ]

  const COLORS = ['#3B82F6', '#8B5CF6', '#EC4899', '#F59E0B', '#10B981']

  return (
    <div className="space-y-8 py-8">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold mb-2 gradient-text">Analytics Dashboard</h1>
        <p className="text-gray-400">Detailed insights and model performance metrics</p>
      </div>

      {/* Feature Importance Chart */}
      <div className="glass-effect-dark p-6 rounded-xl">
        <h3 className="text-2xl font-bold mb-6">Top 10 Most Important Features</h3>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={featureImportance}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="feature" stroke="#9CA3AF" angle={-45} textAnchor="end" height={100} />
            <YAxis stroke="#9CA3AF" />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1F2937',
                border: '1px solid #4B5563',
                borderRadius: '8px',
              }}
            />
            <Bar dataKey="importance" fill="#3B82F6" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Score Distribution */}
        <div className="glass-effect-dark p-6 rounded-xl">
          <h3 className="text-2xl font-bold mb-6">Score Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={scoreDistribution}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {scoreDistribution.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Activity Trends */}
        <div className="glass-effect-dark p-6 rounded-xl">
          <h3 className="text-2xl font-bold mb-6">Average Score Trends</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={activityTrends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="month" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1F2937',
                  border: '1px solid #4B5563',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="scores" fill="#8B5CF6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Profile Metrics Radar */}
      <div className="glass-effect-dark p-6 rounded-xl">
        <h3 className="text-2xl font-bold mb-6">Profile Metrics Radar</h3>
        <ResponsiveContainer width="100%" height={400}>
          <RadarChart data={profileMetrics}>
            <PolarGrid stroke="#4B5563" />
            <PolarAngleAxis dataKey="name" stroke="#9CA3AF" />
            <PolarRadiusAxis stroke="#9CA3AF" />
            <Radar
              name="Score"
              dataKey="value"
              stroke="#3B82F6"
              fill="#3B82F6"
              fillOpacity={0.6}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: '#1F2937',
                border: '1px solid #4B5563',
                borderRadius: '8px',
              }}
            />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard title="Total Analyses" value="2,847" change="+12%" />
        <StatCard title="Avg Score" value="62%" change="+5%" />
        <StatCard title="Success Rate" value="68%" change="+3%" />
        <StatCard title="Active Users" value="1,245" change="+8%" />
      </div>

      {/* Model Performance */}
      <div className="glass-effect-dark p-6 rounded-xl">
        <h3 className="text-2xl font-bold mb-6">Model Performance</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <PerformanceMetric label="Accuracy" value="94.2%" />
          <PerformanceMetric label="ROC-AUC" value="0.952" />
          <PerformanceMetric label="Precision" value="91.8%" />
          <PerformanceMetric label="Recall" value="89.3%" />
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, change }) {
  return (
    <div className="glass-effect-dark p-4 rounded-lg text-center">
      <p className="text-gray-400 text-sm mb-2">{title}</p>
      <p className="text-3xl font-bold mb-1">{value}</p>
      <p className="text-green-400 text-sm">✓ {change}</p>
    </div>
  )
}

function PerformanceMetric({ label, value }) {
  return (
    <div className="text-center p-4 bg-blue-500/10 border border-blue-400/30 rounded-lg">
      <p className="text-gray-400 text-sm mb-2">{label}</p>
      <p className="text-2xl font-bold text-blue-400">{value}</p>
    </div>
  )
}
