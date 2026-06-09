import { FaCheckCircle, FaExclamationCircle } from 'react-icons/fa'

export default function StrengthsWeaknesses({ strengths, weaknesses }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      {/* Strengths */}
      <div className="glass-effect-dark p-6">
        <h3 className="text-xl font-bold mb-4 flex items-center gap-2 text-green-400">
          <FaCheckCircle /> Strengths
        </h3>
        <div className="space-y-3">
          {strengths && strengths.length > 0 ? (
            strengths.map((item, idx) => (
              <div key={idx} className="bg-green-500/10 border border-green-500/30 rounded-lg p-3">
                <p className="font-semibold text-green-300">{item.feature}</p>
                <p className="text-sm text-gray-300">Impact: {(item.impact * 100).toFixed(1)}%</p>
                <p className="text-xs text-gray-400 mt-1">Value: {item.value.toFixed(3)}</p>
              </div>
            ))
          ) : (
            <p className="text-gray-400">No significant strengths identified.</p>
          )}
        </div>
      </div>

      {/* Weaknesses */}
      <div className="glass-effect-dark p-6">
        <h3 className="text-xl font-bold mb-4 flex items-center gap-2 text-red-400">
          <FaExclamationCircle /> Weaknesses
        </h3>
        <div className="space-y-3">
          {weaknesses && weaknesses.length > 0 ? (
            weaknesses.map((item, idx) => (
              <div key={idx} className="bg-red-500/10 border border-red-500/30 rounded-lg p-3">
                <p className="font-semibold text-red-300">{item.feature}</p>
                <p className="text-sm text-gray-300">Impact: {Math.abs(item.impact * 100).toFixed(1)}%</p>
                <p className="text-xs text-gray-400 mt-1">Value: {item.value.toFixed(3)}</p>
              </div>
            ))
          ) : (
            <p className="text-gray-400">No significant weaknesses identified.</p>
          )}
        </div>
      </div>
    </div>
  )
}
