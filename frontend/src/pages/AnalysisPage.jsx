import { FaArrowLeft, FaUsers, FaStar, FaCodeBranch, FaFire } from 'react-icons/fa'
import ScoreCard from '../components/ScoreCard'
import StrengthsWeaknesses from '../components/StrengthsWeaknesses'
import RecommendationsCard from '../components/RecommendationsCard'

export default function AnalysisPage({ data, onBack }) {
  return (
    <div className="space-y-8 py-8">
      {/* Back Button */}
      <button
        onClick={onBack}
        className="flex items-center gap-2 text-blue-400 hover:text-blue-300 transition mb-4"
      >
        <FaArrowLeft /> Back to Home
      </button>

      {/* Title */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold mb-2">Analysis for @{data.username}</h1>
        <p className="text-gray-400">Detailed breakdown of your GitHub profile</p>
      </div>

      {/* Score Card */}
      <ScoreCard
        score={data.score}
        prediction={data.prediction}
        confidence={data.confidence}
      />

      {/* Metrics Section */}
      {data.metrics && (
        <div className="glass-effect-dark p-6">
          <h3 className="text-2xl font-bold mb-6">Profile Metrics</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
            <MetricCard icon={<FaUsers />} label="Followers" value={data.metrics.followers} />
            <MetricCard icon={<FaStar />} label="Stars" value={data.metrics.total_stars} />
            <MetricCard icon={<FaCodeBranch />} label="Forks" value={data.metrics.total_forks} />
            <MetricCard icon={<FaFire />} label="Repos" value={data.metrics.public_repos} />
            <MetricCard
              icon={<FaArrowLeft />}
              label="Account Age"
              value={`${Math.floor(data.metrics.account_age_days / 365)}y`}
            />
          </div>

          {/* Languages */}
          {data.metrics.languages && Object.keys(data.metrics.languages).length > 0 && (
            <div className="mt-6">
              <h4 className="font-semibold mb-3">Languages Used</h4>
              <div className="flex flex-wrap gap-2">
                {Object.entries(data.metrics.languages).map(([lang, count]) => (
                  <span
                    key={lang}
                    className="px-3 py-1 bg-blue-500/20 border border-blue-400/30 rounded-full text-sm"
                  >
                    {lang} <span className="text-xs text-gray-400">({count})</span>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Strengths & Weaknesses */}
      <StrengthsWeaknesses strengths={data.strengths} weaknesses={data.weaknesses} />

      {/* Recommendations */}
      <RecommendationsCard recommendations={data.recommendations} />

      {/* Technology Recommendations */}
      {data.technology_recommendations && data.technology_recommendations.length > 0 && (
        <div className="glass-effect-dark p-6">
          <h3 className="text-2xl font-bold mb-6">Recommended Technologies</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.technology_recommendations.map((tech, idx) => (
              <div
                key={idx}
                className="bg-purple-500/10 border border-purple-400/30 rounded-lg p-4"
              >
                <h4 className="font-semibold text-purple-300 mb-2">{tech.technology}</h4>
                <p className="text-sm text-gray-300 mb-2">{tech.message}</p>
                <p className="text-xs text-gray-400">💡 {tech.action}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Job Role Recommendations */}
      {data.role_recommendations && data.role_recommendations.length > 0 && (
        <div className="glass-effect-dark p-6">
          <h3 className="text-2xl font-bold mb-6">Suitable Job Roles</h3>
          <div className="space-y-4">
            {data.role_recommendations.map((role, idx) => {
              const matchScore = role.match_score;
              const scoreColor = matchScore >= 80 ? 'text-green-400' : matchScore >= 60 ? 'text-yellow-400' : 'text-orange-400';
              const barColor = matchScore >= 80 ? 'bg-green-500' : matchScore >= 60 ? 'bg-yellow-500' : 'bg-orange-500';
              
              return (
                <div key={idx} className="p-4 bg-gradient-to-r from-gray-800 to-gray-700 border border-gray-600/30 rounded-lg hover:border-gray-500/50 transition">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <h4 className="font-semibold text-lg text-white mb-1">{role.role}</h4>
                      <p className="text-sm text-gray-400">
                        {role.key_technologies.slice(0, 3).join(', ')}
                        {role.key_technologies.length > 3 ? ` +${role.key_technologies.length - 3} more` : ''}
                      </p>
                    </div>
                    <div className="text-right ml-4">
                      <p className={`text-3xl font-bold ${scoreColor}`}>{matchScore.toFixed(0)}%</p>
                      <p className="text-xs text-gray-400">Match Score</p>
                    </div>
                  </div>
                  
                  {/* Progress Bar */}
                  <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
                    <div
                      className={`h-full ${barColor} transition-all duration-500 ease-out shadow-lg`}
                      style={{ width: `${Math.min(matchScore, 100)}%` }}
                    />
                  </div>
                  
                  {/* Score Indicators */}
                  <div className="flex justify-between text-xs text-gray-500 mt-2">
                    <span>0%</span>
                    <span>50%</span>
                    <span>100%</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  )
}

function MetricCard({ icon, label, value }) {
  return (
    <div className="text-center p-4 bg-blue-500/10 border border-blue-400/30 rounded-lg">
      <div className="text-2xl text-blue-400 mb-2 flex justify-center">{icon}</div>
      <p className="text-gray-400 text-sm mb-1">{label}</p>
      <p className="text-2xl font-bold">{value}</p>
    </div>
  )
}
