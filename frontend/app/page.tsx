import Chatbot from '@/components/Chatbot'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-8">
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            Pokedex Assistant
          </h1>
          <p className="text-xl text-gray-600">
            Ask me anything about Pokemon!
          </p>
        </div>
        
        <div className="max-w-4xl mx-auto bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">Example Questions:</h2>
          <ul className="list-disc list-inside text-gray-700 space-y-2 mb-8">
            <li>What types is Charizard weak to?</li>
            <li>What is Gengar's HP?</li>
            <li>List the fairy pokemon</li>
            <li>What types are effective against fire type?</li>
            <li>Tell me about Pikachu</li>
            <li>What does Metapod evolve from?</li>
          </ul>
        </div>
      </div>
      
      <Chatbot />
    </main>
  )
}
