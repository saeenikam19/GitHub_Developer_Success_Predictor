import { FaGithub, FaLinkedin, FaTwitter } from 'react-icons/fa'

export default function Footer() {
  const currentYear = new Date().getFullYear()

  return (
    <footer className="bg-gray-900/50 backdrop-blur border-t border-purple-500/30 mt-12">
      <div className="container mx-auto px-4 py-8 max-w-7xl">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
          {/* About */}
          <div>
            <h3 className="font-semibold mb-4 text-lg">About</h3>
            <p className="text-gray-400 text-sm">
              GitHub Developer Success Predictor uses machine learning to predict your chances
              of being shortlisted based on your GitHub profile analysis.
            </p>
          </div>

          {/* Links */}
          <div>
            <h3 className="font-semibold mb-4 text-lg">Resources</h3>
            <ul className="text-gray-400 text-sm space-y-2">
              <li>
                <a href="#" className="hover:text-blue-400 transition">
                  Documentation
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-blue-400 transition">
                  API Reference
                </a>
              </li>
              <li>
                <a href="#" className="hover:text-blue-400 transition">
                  GitHub Repository
                </a>
              </li>
            </ul>
          </div>

          {/* Social */}
          <div>
            <h3 className="font-semibold mb-4 text-lg">Follow Us</h3>
            <div className="flex gap-4">
              <a href="#" className="text-gray-400 hover:text-blue-400 transition text-xl">
                <FaGithub />
              </a>
              <a href="#" className="text-gray-400 hover:text-blue-400 transition text-xl">
                <FaLinkedin />
              </a>
              <a href="#" className="text-gray-400 hover:text-blue-400 transition text-xl">
                <FaTwitter />
              </a>
            </div>
          </div>
        </div>

        <div className="border-t border-gray-700/50 pt-8 text-center text-gray-400 text-sm">
          <p>&copy; {currentYear} GitHub Developer Success Predictor. All rights reserved.</p>
        </div>
      </div>
    </footer>
  )
}
