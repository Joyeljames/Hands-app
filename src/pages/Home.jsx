import { useNavigate } from 'react-router-dom'

function Home() {
  const navigate = useNavigate()

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center p-6">
      <div className="w-full max-w-sm text-center">

        {/* Logo */}
        <h1 
          className="text-4xl font-black text-gray-900 tracking-tight"
          style={{ fontFamily: "'Outfit', sans-serif" }}
        >
          Hands
        </h1>
        <p className="text-gray-400 text-sm mt-1" style={{ fontFamily: "'Outfit', sans-serif" }}>
          What are you looking for?
        </p>

        {/* Two options */}
        <div className="mt-10 space-y-4">

          <button
            onClick={() => navigate('/search')}
            className="w-full bg-white border border-gray-200 rounded-2xl p-6 text-left hover:border-green-500 hover:shadow-md transition-all duration-300 group"
          >
            <div className="text-3xl mb-2">🔍</div>
            <h2 
              className="text-xl font-bold text-gray-900 group-hover:text-green-600 transition-colors"
              style={{ fontFamily: "'Outfit', sans-serif" }}
            >
              Find a Worker
            </h2>
            <p className="text-gray-400 text-sm mt-1">
              Describe your problem. We'll find someone nearby.
            </p>
          </button>

          <button
            onClick={() => navigate('/register')}
            className="w-full bg-white border border-gray-200 rounded-2xl p-6 text-left hover:border-green-500 hover:shadow-md transition-all duration-300 group"
          >
            <div className="text-3xl mb-2">🛠️</div>
            <h2 
              className="text-xl font-bold text-gray-900 group-hover:text-green-600 transition-colors"
              style={{ fontFamily: "'Outfit', sans-serif" }}
            >
              Join as Worker
            </h2>
            <p className="text-gray-400 text-sm mt-1">
              Register your skills. Start getting jobs today.
            </p>
          </button>

        </div>

        <p className="text-gray-300 text-xs mt-8 tracking-widest uppercase">
          Available in Nagercoil
        </p>

      </div>
    </div>
  )
}

export default Home