import { useState, useEffect } from 'react'
import { FaGithub, FaSpinner } from 'react-icons/fa'
import Header from './components/Header'
import HomePage from './pages/HomePage'
import AnalysisPage from './pages/AnalysisPage'
import AnalyticsPage from './pages/AnalyticsPage'
import Footer from './components/Footer'
import apiService from './services/api'

export default function App() {
  const [currentPage, setCurrentPage] = useState('home')
  const [analysisData, setAnalysisData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [modelReady, setModelReady] = useState(false)

  // Check if model is ready on mount
  useEffect(() => {
    const checkModelStatus = async () => {
      try {
        await apiService.healthCheck()
        setModelReady(true)
      } catch (err) {
        console.warn('Model may not be trained yet')
        setModelReady(false)
      }
    }
    checkModelStatus()
  }, [])

  const handleAnalyze = async (username) => {
    setLoading(true)
    setError(null)

    try {
      const data = await apiService.analyzeProfileExtended(username)
      setAnalysisData(data)
      setCurrentPage('analysis')
    } catch (err) {
      setError(err.message || 'Failed to analyze profile')
    } finally {
      setLoading(false)
    }
  }

  const handleTrainModel = async () => {
    setLoading(true)
    setError(null)

    try {
      await apiService.trainModel()
      setModelReady(true)
      // Wait a bit for training to start
      setTimeout(() => {
        setError('Model training started in background. Please wait a few minutes and try again.')
      }, 1000)
    } catch (err) {
      setError(err.message || 'Failed to train model')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 text-white">
      <Header currentPage={currentPage} setCurrentPage={setCurrentPage} />

      <main className="flex-1 container mx-auto px-4 py-8 max-w-7xl">
        {/* Error display */}
        {error && (
          <div className="mb-6 p-4 bg-red-500/20 border border-red-500/50 rounded-lg text-red-200">
            {error}
          </div>
        )}

        {/* Loading spinner */}
        {loading && (
          <div className="flex items-center justify-center py-12">
            <FaSpinner className="text-4xl animate-spin text-blue-400" />
          </div>
        )}

        {/* Model not ready warning */}
        {!modelReady && !loading && (
          <div className="mb-6 p-6 glass-effect-dark border-l-4 border-yellow-400">
            <h3 className="text-lg font-semibold mb-2 text-yellow-400">Model Not Ready</h3>
            <p className="mb-4">The ML model needs to be trained before you can analyze profiles.</p>
            <button
              onClick={handleTrainModel}
              className="px-6 py-2 bg-blue-500 hover:bg-blue-600 rounded-lg font-semibold transition"
            >
              Train Model Now
            </button>
          </div>
        )}

        {/* Page content */}
        {!loading && modelReady && (
          <>
            {currentPage === 'home' && (
              <HomePage onAnalyze={handleAnalyze} loading={loading} />
            )}
            {currentPage === 'analysis' && analysisData && (
              <AnalysisPage data={analysisData} onBack={() => setCurrentPage('home')} />
            )}
            {currentPage === 'analytics' && (
              <AnalyticsPage />
            )}
          </>
        )}
      </main>

      <Footer />
    </div>
  )
}
