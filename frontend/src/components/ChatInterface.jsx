import React, { useState, useRef, useEffect } from 'react'
import { Send, User, Bot } from 'lucide-react'

const ChatInterface = ({ messages, onSendMessage, isLoading }) => {
  const [inputMessage, setInputMessage] = useState('')
  const [userContext, setUserContext] = useState({
    experience_level: '',
    current_role: '',
    skills: [],
    interests: [],
    education: '',
    location: ''
  })
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (inputMessage.trim() && !isLoading) {
      onSendMessage(inputMessage, userContext)
      setInputMessage('')
    }
  }

  const addSkill = (skill) => {
    if (skill.trim() && !userContext.skills.includes(skill.trim())) {
      setUserContext(prev => ({
        ...prev,
        skills: [...prev.skills, skill.trim()]
      }))
    }
  }

  const removeSkill = (skillToRemove) => {
    setUserContext(prev => ({
      ...prev,
      skills: prev.skills.filter(skill => skill !== skillToRemove)
    }))
  }

  const addInterest = (interest) => {
    if (interest.trim() && !userContext.interests.includes(interest.trim())) {
      setUserContext(prev => ({
        ...prev,
        interests: [...prev.interests, interest.trim()]
      }))
    }
  }

  const removeInterest = (interestToRemove) => {
    setUserContext(prev => ({
      ...prev,
      interests: prev.interests.filter(interest => interest !== interestToRemove)
    }))
  }

  return (
    <div className="flex flex-col h-[600px]">
      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto mb-4 space-y-4 scrollbar-hide">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 py-8">
            <div className="text-4xl mb-2">👋</div>
            <p>Tell me about your background and career goals!</p>
          </div>
        )}
        
        {messages.map((message) => (
          <div
            key={message.id}
            className={`chat-message ${
              message.type === 'user' ? 'user-message' : 'assistant-message'
            }`}
          >
            <div className="flex items-start space-x-3">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                message.type === 'user' ? 'bg-white text-career-500' : 'bg-career-100 text-career-600'
              }`}>
                {message.type === 'user' ? <User size={16} /> : <Bot size={16} />}
              </div>
              <div className="flex-1">
                <p className="text-sm">{message.content}</p>
                <p className="text-xs text-gray-400 mt-1">
                  {new Date(message.timestamp).toLocaleTimeString()}
                </p>
              </div>
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="chat-message assistant-message">
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 rounded-full bg-career-100 text-career-600 flex items-center justify-center">
                <Bot size={16} />
              </div>
              <div className="flex-1">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-career-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-career-400 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                  <div className="w-2 h-2 bg-career-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                </div>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* User Context Form */}
      <div className="bg-gray-50 rounded-lg p-4 mb-4">
        <h3 className="text-sm font-medium text-gray-700 mb-3">Your Profile (Optional)</h3>
        
        <div className="grid grid-cols-2 gap-3 mb-3">
          <div>
            <label className="block text-xs text-gray-600 mb-1">Experience Level</label>
            <select
              value={userContext.experience_level}
              onChange={(e) => setUserContext(prev => ({ ...prev, experience_level: e.target.value }))}
              className="w-full text-sm border border-gray-300 rounded px-2 py-1"
            >
              <option value="">Select...</option>
              <option value="entry">Entry Level</option>
              <option value="mid">Mid Level</option>
              <option value="senior">Senior Level</option>
              <option value="executive">Executive</option>
            </select>
          </div>
          
          <div>
            <label className="block text-xs text-gray-600 mb-1">Education</label>
            <input
              type="text"
              placeholder="e.g., Computer Science"
              value={userContext.education}
              onChange={(e) => setUserContext(prev => ({ ...prev, education: e.target.value }))}
              className="w-full text-sm border border-gray-300 rounded px-2 py-1"
            />
          </div>
        </div>

        <div className="mb-3">
          <label className="block text-xs text-gray-600 mb-1">Skills</label>
          <div className="flex flex-wrap gap-1 mb-2">
            {userContext.skills.map((skill, index) => (
              <span
                key={index}
                className="skill-tag cursor-pointer hover:bg-career-200"
                onClick={() => removeSkill(skill)}
              >
                {skill} ×
              </span>
            ))}
          </div>
          <input
            type="text"
            placeholder="Add a skill and press Enter"
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                addSkill(e.target.value)
                e.target.value = ''
              }
            }}
            className="w-full text-sm border border-gray-300 rounded px-2 py-1"
          />
        </div>

        <div className="mb-3">
          <label className="block text-xs text-gray-600 mb-1">Interests</label>
          <div className="flex flex-wrap gap-1 mb-2">
            {userContext.interests.map((interest, index) => (
              <span
                key={index}
                className="skill-tag cursor-pointer hover:bg-career-200"
                onClick={() => removeInterest(interest)}
              >
                {interest} ×
              </span>
            ))}
          </div>
          <input
            type="text"
            placeholder="Add an interest and press Enter"
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                addInterest(e.target.value)
                e.target.value = ''
              }
            }}
            className="w-full text-sm border border-gray-300 rounded px-2 py-1"
          />
        </div>
      </div>

      {/* Message Input */}
      <form onSubmit={handleSubmit} className="flex space-x-2">
        <input
          type="text"
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          placeholder="Describe your background, skills, and career goals..."
          disabled={isLoading}
          className="flex-1 border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-career-500 focus:border-transparent"
        />
        <button
          type="submit"
          disabled={!inputMessage.trim() || isLoading}
          className="bg-career-500 text-white px-4 py-2 rounded-lg hover:bg-career-600 disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  )
}

export default ChatInterface