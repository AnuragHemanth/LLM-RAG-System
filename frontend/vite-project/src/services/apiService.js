// API base URL - update this to match your backend
const API_BASE_URL = 'http://localhost:8000'

class ApiService {
  // Upload PDF file with LLM type
  async uploadPDF(file, llmType) {
    const formData = new FormData()
    formData.append('file', file)
    
    try {
      const response = await fetch(`${API_BASE_URL}/upload?llm_type=${llmType}`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Upload failed')
      }

      return await response.json()
    } catch (error) {
      console.error('Upload error:', error)
      throw error
    }
  }

  // Ask question to specific LLM
  async askQuestion(question, llmType, maxTokens = 512) {
    try {
      const response = await fetch(`${API_BASE_URL}/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: question,
          llm_type: llmType,
          max_tokens: maxTokens
        })
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Query failed')
      }

      return await response.json()
    } catch (error) {
      console.error('Query error:', error)
      throw error
    }
  }

  // Get available LLM types
  async getAvailableLLMs() {
    try {
      const response = await fetch(`${API_BASE_URL}/llms`)
      return await response.json()
    } catch (error) {
      console.error('Failed to get available LLMs:', error)
      throw error
    }
  }

  // Health check
  async healthCheck() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`)
      return await response.json()
    } catch (error) {
      console.error('Health check failed:', error)
      throw error
    }
  }
}

export default new ApiService()
