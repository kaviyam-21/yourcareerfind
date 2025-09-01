import React, { useState } from 'react'
import ChatInterface from './components/ChatInterface'
import CareerOutput from './components/CareerOutput'
import LoadingSpinner from './components/LoadingSpinner'

function App() {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [careerResponse, setCareerResponse] = useState(null)

  const sendMessage = async (message, userContext) => {
    setIsLoading(true)
    
    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: message,
      timestamp: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMessage])

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          user_context: userContext
        })
      })

      if (!response.ok) {
        throw new Error('Failed to get response')
      }

      const data = await response.json()
      
      // Add assistant message to chat
      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: 'I\'ve analyzed your profile and found some great career opportunities for you!',
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, assistantMessage])
      
      // Set career response for detailed view
      setCareerResponse(data)
      
    } catch (error) {
      console.error('Error:', error)
      const errorMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: 'Sorry, I encountered an error while processing your request. Please try again.',
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const clearChat = () => {
    setMessages([])
    setCareerResponse(null)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-career-50 to-primary-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold gradient-text mb-2">
            FindYourCareer
          </h1>
          <p className="text-gray-600 text-lg">
            AI-powered career guidance with personalized roadmaps
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 max-w-7xl mx-auto">
          {/* Chat Interface */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-semibold text-gray-800">Chat with AI</h2>
              <button
                onClick={clearChat}
                className="text-sm text-gray-500 hover:text-gray-700"
              >
                Clear Chat
              </button>
            </div>
            
            <ChatInterface 
              messages={messages}
              onSendMessage={sendMessage}
              isLoading={isLoading}
            />
          </div>

          {/* Career Output */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-xl font-semibold text-gray-800 mb-4">
              Career Recommendations
            </h2>
            
            {isLoading && (
              <div className="flex items-center justify-center py-8">
                <LoadingSpinner />
                <span className="ml-3 text-gray-600">Analyzing your profile...</span>
              </div>
            )}
            
            {careerResponse && !isLoading && (
              <CareerOutput response={careerResponse} />
            )}
            
            {!careerResponse && !isLoading && (
              <div className="text-center py-8 text-gray-500">
                <div className="text-6xl mb-4">🎯</div>
                <p>Start a conversation to get personalized career recommendations</p>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <footer className="text-center mt-12 text-gray-500 text-sm">
          <p>
            Powered by AI • Built with FastAPI & React • 
            <a href="#" className="text-career-600 hover:text-career-700 ml-1">
              Learn more about our methodology
            </a>
          </p>
        </footer>
      </div>
    </div>
  )
}

export default App