import { FaLightbulb, FaArrowRight } from 'react-icons/fa'
import clsx from 'clsx'

export default function RecommendationsCard({ recommendations }) {
  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high':
        return 'border-l-4 border-red-500 bg-red-500/10'
      case 'medium':
        return 'border-l-4 border-yellow-500 bg-yellow-500/10'
      case 'low':
        return 'border-l-4 border-blue-500 bg-blue-500/10'
      default:
        return 'border-l-4 border-gray-500 bg-gray-500/10'
    }
  }

  const getPriorityBadge = (priority) => {
    const classes = 'px-2 py-1 rounded text-xs font-semibold uppercase'
    switch (priority) {
      case 'high':
        return <span className={`${classes} bg-red-500/30 text-red-300`}>High</span>
      case 'medium':
        return <span className={`${classes} bg-yellow-500/30 text-yellow-300`}>Medium</span>
      case 'low':
        return <span className={`${classes} bg-blue-500/30 text-blue-300`}>Low</span>
      default:
        return null
    }
  }

  return (
    <div className="glass-effect-dark p-6">
      <h3 className="text-2xl font-bold mb-6 flex items-center gap-2">
        <FaLightbulb className="text-yellow-400" /> Recommendations
      </h3>

      {recommendations && recommendations.length > 0 ? (
        <div className="space-y-4">
          {recommendations.map((rec, idx) => (
            <div
              key={idx}
              className={clsx('p-4 rounded-lg', getPriorityColor(rec.priority))}
            >
              <div className="flex items-start justify-between mb-2">
                <h4 className="font-semibold text-lg flex-1">
                  {idx + 1}. {rec.feature.replace(/_/g, ' ').toUpperCase()}
                </h4>
                {getPriorityBadge(rec.priority)}
              </div>

              <p className="text-gray-300 mb-3">{rec.message}</p>

              <div className="grid grid-cols-3 gap-3 text-sm">
                <div>
                  <p className="text-gray-400">Current</p>
                  <p className="font-semibold">{rec.current_value.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-400">Target</p>
                  <p className="font-semibold">{rec.target_value.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-400">Gap</p>
                  <p className="font-semibold text-yellow-400">{rec.gap.toFixed(2)}</p>
                </div>
              </div>

              {/* Progress bar */}
              <div className="mt-3 bg-gray-700/50 rounded-full h-2">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-blue-400 to-purple-500"
                  style={{
                    width: `${Math.min((rec.current_value / rec.target_value) * 100, 100)}%`,
                  }}
                ></div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-8 text-gray-400">
          <FaArrowRight className="text-3xl mx-auto mb-2 opacity-50" />
          <p>No recommendations at this time. Great job!</p>
        </div>
      )}
    </div>
  )
}
