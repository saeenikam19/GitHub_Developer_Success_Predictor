import { useState } from 'react'
import { FaGithub, FaSearch, FaRocket } from 'react-icons/fa'

export default function HomePage({ onAnalyze, loading }) {
  const [username, setUsername] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    setError('')

    if (!username.trim()) {
      setError('Please enter a GitHub username')
      return
    }

    onAnalyze(username)
  }

  return (
    <div className="space-y-12 py-12">
      {/* Hero Section */}
      <div className="text-center mb-12">
        <h1 className="text-5xl md:text-6xl font-bold mb-4 gradient-text">
          GitHub Developer Success Predictor
        </h1>
        <p className="text-xl text-gray-300 mb-8">
          Discover your probability of being shortlisted for your next job opportunity
        </p>
        <p className="text-gray-400">
          Simply enter your GitHub username and let our AI analyze your profile
        </p>
      </div>

      {/* Search Section */}
      <div className="max-w-2xl mx-auto mb-12">
        <form onSubmit={handleSubmit} className="glass-effect-dark p-8 rounded-2xl">
          <div className="flex flex-col gap-4">
            <div className="relative">
              <FaGithub className="absolute left-4 top-4 text-2xl text-blue-400" />
              <input
                type="text"
                placeholder="Enter GitHub username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                disabled={loading}
                className="w-full pl-14 pr-4 py-4 bg-gray-800/50 border border-gray-600/50 rounded-lg focus:outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-400/20 transition disabled:opacity-50"
              />
            </div>

            {error && (
              <p className="text-red-400 text-sm">{error}</p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 rounded-lg font-semibold text-white transition flex items-center justify-center gap-2 disabled:opacity-50"
            >
              <FaSearch /> Analyze Profile
            </button>
          </div>
        </form>
      </div>

      {/* Features Section */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <FeatureCard
          icon={<FaGithub className="text-3xl" />}
          title="GitHub Analysis"
          description="Comprehensive analysis of your GitHub profile including repositories, contributions, and activity"
        />
        <FeatureCard
          icon={<FaRocket className="text-3xl" />}
          title="ML Powered"
          description="XGBoost machine learning model trained on thousands of developer profiles"
        />
        <FeatureCard
          icon={<FaSearch className="text-3xl" />}
          title="AI Explainability"
          description="SHAP-powered explanations showing exactly what impacts your score"
        />
      </div>

      {/* Info Section */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-12">
        <div className="glass-effect-dark p-6 rounded-xl">
          <h3 className="text-xl font-bold mb-4">What We Analyze</h3>
          <ul className="space-y-2 text-gray-300">
            <li>✓ Repository quality and popularity</li>
            <li>✓ Contribution activity and consistency</li>
            <li>✓ Programming language diversity</li>
            <li>✓ Collaboration and pull requests</li>
            <li>✓ Project documentation</li>
            <li>✓ Profile completeness</li>
          </ul>
        </div>

        <div className="glass-effect-dark p-6 rounded-xl">
          <h3 className="text-xl font-bold mb-4">You'll Receive</h3>
          <ul className="space-y-2 text-gray-300">
            <li>✓ Shortlist probability score</li>
            <li>✓ Profile strengths breakdown</li>
            <li>✓ Areas for improvement</li>
            <li>✓ Personalized recommendations</li>
            <li>✓ Job role suitability</li>
            <li>✓ Technology match insights</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

function FeatureCard({ icon, title, description }) {
  return (
    <div className="glass-effect-dark p-6 text-center hover:bg-white/20 transition cursor-pointer">
      <div className="text-blue-400 mb-4 flex justify-center">{icon}</div>
      <h3 className="text-xl font-bold mb-2">{title}</h3>
      <p className="text-gray-400 text-sm">{description}</p>
    </div>
  )
}
