import { useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'

function Landing() {
  const navigate = useNavigate()
  const [show, setShow] = useState(false)
  const [showTag, setShowTag] = useState(false)

  useEffect(() => {
    setTimeout(() => setShow(true), 200)
    setTimeout(() => setShowTag(true), 800)
  }, [])

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center p-6">
      <div className="text-center">
        
        {/* Logo */}
        <div className={`transition-all duration-1000 ${show ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-8'}`}>
          <h1 
            className="text-7xl font-black text-gray-900 tracking-tight"
            style={{ fontFamily: "'Outfit', sans-serif" }}
          >
            Hands
          </h1>
          <div className="w-16 h-1.5 bg-green-500 mx-auto mt-3 rounded-full"></div>
        </div>

        {/* Tagline */}
        <div className={`transition-all duration-1000 delay-300 ${showTag ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'}`}>
          <p 
            className="text-gray-500 mt-6 text-lg tracking-wide"
            style={{ fontFamily: "'Outfit', sans-serif" }}
          >
            Skilled hands. Right next to you.
          </p>
        </div>

        {/* Get Started */}
        <div className={`transition-all duration-1000 delay-500 ${showTag ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-6'}`}>
          <button
            onClick={() => navigate('/home')}
            className="mt-10 bg-gray-900 text-white px-10 py-3.5 rounded-full text-lg font-semibold hover:bg-green-600 transition-colors duration-300"
            style={{ fontFamily: "'Outfit', sans-serif" }}
          >
            Get Started →
          </button>
          
          <p className="text-gray-400 text-xs mt-6 tracking-widest uppercase">
            Nagercoil &bull; Tamil Nadu
          </p>
        </div>

      </div>
    </div>
  )
}

export default Landing