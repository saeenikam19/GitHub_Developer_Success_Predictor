import clsx from 'clsx'

export default function ScoreCard({ score, prediction, confidence }) {
  const getScoreColor = (score) => {
    if (score >= 80) return 'score-excellent'
    if (score >= 60) return 'score-good'
    if (score >= 40) return 'score-fair'
    return 'score-poor'
  }

  const getScoreBgColor = (score) => {
    if (score >= 80) return 'from-green-500 to-green-600'
    if (score >= 60) return 'from-blue-500 to-blue-600'
    if (score >= 40) return 'from-yellow-500 to-yellow-600'
    return 'from-red-500 to-red-600'
  }

  return (
    <div className="glass-effect-dark p-8 text-center">
      {/* Score Circle */}
      <div className={`w-40 h-40 mx-auto mb-6 rounded-full bg-gradient-to-br ${getScoreBgColor(score)} flex items-center justify-center shadow-2xl`}>
        <div className="text-center">
          <div className={clsx('text-6xl font-bold', getScoreColor(score))}>
            {score}
          </div>
          <div className="text-sm text-gray-200 mt-2">% Shortlist Rate</div>
        </div>
      </div>

      {/* Prediction */}
      <h2 className="text-2xl font-bold mb-2">{prediction}</h2>
      <p className="text-gray-400 mb-4">Confidence: {(confidence * 100).toFixed(1)}%</p>

      {/* Progress Bar */}
      <div className="w-full bg-gray-700/50 rounded-full h-3">
        <div
          className={clsx('h-3 rounded-full bg-gradient-to-r', getScoreBgColor(score))}
          style={{ width: `${score}%` }}
        ></div>
      </div>

      {/* Assessment */}
      <p className="text-sm text-gray-400 mt-6">
        {score >= 80 && 'Excellent profile! You are a strong candidate.'}
        {score >= 60 && score < 80 && 'Good profile with potential for improvement.'}
        {score >= 40 && score < 60 && 'Fair profile. Follow recommendations to improve.'}
        {score < 40 && 'Profile needs significant improvement.'}
      </p>
    </div>
  )
}
