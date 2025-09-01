import React, { useState } from 'react'
import { Calendar, Target, BookOpen, CheckCircle, TrendingUp, FileText } from 'lucide-react'

const CareerOutput = ({ response }) => {
  const [expandedRole, setExpandedRole] = useState(0)

  const getConfidenceClass = (score) => {
    if (score >= 0.8) return 'confidence-high'
    if (score >= 0.6) return 'confidence-medium'
    return 'confidence-low'
  }

  const getConfidenceText = (score) => {
    if (score >= 0.8) return 'High Match'
    if (score >= 0.6) return 'Good Match'
    return 'Fair Match'
  }

  if (!response || !response.roles) {
    return (
      <div className="text-center text-gray-500 py-8">
        <p>No career recommendations available</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Reasoning */}
      {response.reasoning && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="text-sm font-medium text-blue-800 mb-2">Analysis</h3>
          <p className="text-sm text-blue-700">{response.reasoning}</p>
        </div>
      )}

      {/* Career Roles */}
      <div className="space-y-4">
        {response.roles.map((role, index) => (
          <div
            key={index}
            className="border border-gray-200 rounded-lg overflow-hidden hover:shadow-md transition-shadow"
          >
            {/* Role Header */}
            <div className="bg-gradient-to-r from-career-50 to-primary-50 p-4">
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-lg font-semibold text-gray-800">{role.title}</h3>
                <span className={`confidence-badge ${getConfidenceClass(role.confidence_score)}`}>
                  {getConfidenceText(role.confidence_score)}
                </span>
              </div>
              
              <p className="text-sm text-gray-600 mb-3">{role.fit_reason}</p>
              
              {/* Skills */}
              <div className="mb-3">
                <h4 className="text-xs font-medium text-gray-700 mb-2 flex items-center">
                  <Target size={12} className="mr-1" />
                  Key Skills
                </h4>
                <div className="flex flex-wrap gap-1">
                  {role.top_skills.map((skill, skillIndex) => (
                    <span key={skillIndex} className="skill-tag">
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              {/* Resume Snippet */}
              <div className="bg-white rounded border p-3">
                <h4 className="text-xs font-medium text-gray-700 mb-2 flex items-center">
                  <FileText size={12} className="mr-1" />
                  Resume Snippet
                </h4>
                <p className="text-sm text-gray-600 italic">"{role.resume_snippet}"</p>
              </div>
            </div>

            {/* Roadmap */}
            <div className="p-4">
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-sm font-medium text-gray-700 flex items-center">
                  <TrendingUp size={14} className="mr-1" />
                  90-Day Action Plan
                </h4>
                <button
                  onClick={() => setExpandedRole(expandedRole === index ? -1 : index)}
                  className="text-xs text-career-600 hover:text-career-700"
                >
                  {expandedRole === index ? 'Collapse' : 'Expand'}
                </button>
              </div>

              {expandedRole === index && (
                <div className="space-y-4">
                  {/* 30 Days */}
                  <div className="roadmap-section">
                    <h5 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                      <Calendar size={12} className="mr-1" />
                      30 Days - Foundation
                    </h5>
                    <div className="space-y-2">
                      {role.roadmap.thirty_days.map((item, itemIndex) => (
                        <div key={itemIndex} className="roadmap-item">
                          <div className="flex items-start">
                            <CheckCircle size={14} className="text-career-500 mr-2 mt-0.5 flex-shrink-0" />
                            <div className="flex-1">
                              <h6 className="text-sm font-medium text-gray-800">{item.task}</h6>
                              <p className="text-xs text-gray-600 mt-1">{item.description}</p>
                              {item.resources && item.resources.length > 0 && (
                                <div className="mt-2">
                                  <span className="text-xs text-gray-500">Resources: </span>
                                  <div className="flex flex-wrap gap-1 mt-1">
                                    {item.resources.map((resource, resIndex) => (
                                      <span
                                        key={resIndex}
                                        className="inline-block bg-career-50 text-career-700 px-2 py-1 rounded text-xs"
                                      >
                                        {resource}
                                      </span>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 60 Days */}
                  <div className="roadmap-section">
                    <h5 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                      <Calendar size={12} className="mr-1" />
                      60 Days - Development
                    </h5>
                    <div className="space-y-2">
                      {role.roadmap.sixty_days.map((item, itemIndex) => (
                        <div key={itemIndex} className="roadmap-item">
                          <div className="flex items-start">
                            <CheckCircle size={14} className="text-career-500 mr-2 mt-0.5 flex-shrink-0" />
                            <div className="flex-1">
                              <h6 className="text-sm font-medium text-gray-800">{item.task}</h6>
                              <p className="text-xs text-gray-600 mt-1">{item.description}</p>
                              {item.resources && item.resources.length > 0 && (
                                <div className="mt-2">
                                  <span className="text-xs text-gray-500">Resources: </span>
                                  <div className="flex flex-wrap gap-1 mt-1">
                                    {item.resources.map((resource, resIndex) => (
                                      <span
                                        key={resIndex}
                                        className="inline-block bg-career-50 text-career-700 px-2 py-1 rounded text-xs"
                                      >
                                        {resource}
                                      </span>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* 90 Days */}
                  <div className="roadmap-section">
                    <h5 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
                      <Calendar size={12} className="mr-1" />
                      90 Days - Launch
                    </h5>
                    <div className="space-y-2">
                      {role.roadmap.ninety_days.map((item, itemIndex) => (
                        <div key={itemIndex} className="roadmap-item">
                          <div className="flex items-start">
                            <CheckCircle size={14} className="text-career-500 mr-2 mt-0.5 flex-shrink-0" />
                            <div className="flex-1">
                              <h6 className="text-sm font-medium text-gray-800">{item.task}</h6>
                              <p className="text-xs text-gray-600 mt-1">{item.description}</p>
                              {item.resources && item.resources.length > 0 && (
                                <div className="mt-2">
                                  <span className="text-xs text-gray-500">Resources: </span>
                                  <div className="flex flex-wrap gap-1 mt-1">
                                    {item.resources.map((resource, resIndex) => (
                                      <span
                                        key={resIndex}
                                        className="inline-block bg-career-50 text-career-700 px-2 py-1 rounded text-xs"
                                      >
                                        {resource}
                                      </span>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Metadata */}
      {response.metadata && (
        <div className="text-xs text-gray-500 border-t pt-4">
          <p>Generated at: {new Date(response.metadata.generated_at).toLocaleString()}</p>
          {response.metadata.retrieval_docs_count && (
            <p>Based on {response.metadata.retrieval_docs_count} career profiles</p>
          )}
          {response.metadata.model_used && (
            <p>Model: {response.metadata.model_used}</p>
          )}
        </div>
      )}
    </div>
  )
}

export default CareerOutput