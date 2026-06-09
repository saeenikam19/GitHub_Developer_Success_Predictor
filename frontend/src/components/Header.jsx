import { FaGithub, FaHome, FaChartBar } from 'react-icons/fa'

export default function Header({ currentPage, setCurrentPage }) {
  return (
    <header className="bg-gray-900/50 backdrop-blur border-b border-purple-500/30">
      <div className="container mx-auto px-4 py-4 max-w-7xl">
        <div className="flex items-center justify-between">
          {/* Logo and Title */}
          <div
            onClick={() => setCurrentPage('home')}
            className="flex items-center gap-3 cursor-pointer hover:opacity-80 transition"
          >
            <FaGithub className="text-3xl text-blue-400" />
            <div>
              <h1 className="text-2xl font-bold gradient-text">Dev Success</h1>
              <p className="text-xs text-gray-400">GitHub Predictor</p>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex gap-6">
            <button
              onClick={() => setCurrentPage('home')}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg transition ${
                currentPage === 'home'
                  ? 'bg-blue-500/30 border border-blue-400/50'
                  : 'hover:bg-gray-800/50'
              }`}
            >
              <FaHome /> Home
            </button>
            <button
              onClick={() => setCurrentPage('analytics')}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg transition ${
                currentPage === 'analytics'
                  ? 'bg-blue-500/30 border border-blue-400/50'
                  : 'hover:bg-gray-800/50'
              }`}
            >
              <FaChartBar /> Analytics
            </button>
          </nav>
        </div>
      </div>
    </header>
  )
}
