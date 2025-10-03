import { useState } from 'react'

const PdfList = ({ uploadedPDFs, setUploadedPDFs }) => {
  const [removing, setRemoving] = useState({})

  // Format file size (same as before)
  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  // Format timestamp (same as before)
  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    })
  }

  // Get status badge styling (same as before)
  const getStatusBadge = (status) => {
    switch (status) {
      case 'success':
        return 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300'
      case 'processing':
        return 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300'
      case 'error':
        return 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300'
      default:
        return 'bg-gray-100 dark:bg-gray-900/30 text-gray-700 dark:text-gray-300'
    }
  }

  // Remove file from list
  const handleRemoveFile = async (indexToRemove, filename) => {
    setRemoving(prev => ({ ...prev, [indexToRemove]: true }))

    try {
      // TODO: Add API call to remove from backend when Charan implements it
      // await apiService.removeFile(filename)

      // For now, just remove from frontend state
      setTimeout(() => {
        setUploadedPDFs(prev => prev.filter((_, index) => index !== indexToRemove))
        setRemoving(prev => {
          const newState = { ...prev }
          delete newState[indexToRemove]
          return newState
        })
      }, 500) // Small delay for UX

    } catch (error) {
      console.error('Error removing file:', error)
      setRemoving(prev => {
        const newState = { ...prev }
        delete newState[indexToRemove]
        return newState
      })
      // TODO: Show error message to user
    }
  }

  // Show file details (placeholder)
  const handleShowDetails = (pdf) => {
    console.log('File details:', pdf)
    // TODO: Open modal or expand details section
  }

  return (
    <div className="flex-1">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-body-md font-medium">Uploaded Files</h3>
        {uploadedPDFs.length > 0 && (
          <span className="text-body-xs text-gray-500 dark:text-gray-400">
            {uploadedPDFs.length} file{uploadedPDFs.length !== 1 ? 's' : ''}
          </span>
        )}
      </div>

      <div className="space-y-2 max-h-96 overflow-y-auto">
        {uploadedPDFs.length === 0 ? (
          <div className="text-center py-8">
            <div className="text-4xl mb-2">📄</div>
            <p className="text-body-sm text-gray-500 dark:text-gray-400">
              No files uploaded yet
            </p>
            <p className="text-body-xs text-gray-400 dark:text-gray-500 mt-1">
              Upload PDF files to start chatting
            </p>
          </div>
        ) : (
          uploadedPDFs.map((pdf, index) => (
            <div 
              key={index} 
              className={`bg-white dark:bg-dark-700 border border-gray-200 dark:border-dark-600 rounded-lg p-3 transition-all duration-300 ${
                removing[index] 
                  ? 'opacity-50 transform scale-95' 
                  : 'hover:shadow-md dark:hover:shadow-dark-md'
              }`}
            >
              {/* File header */}
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center space-x-2 flex-1">
                  <div className="text-red-500 text-lg">📄</div>
                  <div className="flex-1 min-w-0">
                    <p className="text-body-sm font-medium truncate" title={pdf.filename}>
                      {pdf.filename}
                    </p>
                    <div className="flex items-center space-x-2 mt-1">
                      {pdf.file && (
                        <span className="text-body-xs text-gray-500">
                          {formatFileSize(pdf.file.size)}
                        </span>
                      )}
                      <span className="text-body-xs text-gray-400">
                        {formatTime(Date.now())}
                      </span>
                    </div>
                  </div>
                </div>
                
                {/* Status badge */}
                <span className={`px-2 py-1 rounded-full text-body-xs font-medium ${getStatusBadge(pdf.status)}`}>
                  {removing[index] ? 'Removing...' : pdf.status}
                </span>
              </div>

              {/* File details */}
              <div className="space-y-1">
                {pdf.chunks_created > 0 && (
                  <div className="flex items-center justify-between text-body-xs">
                    <span className="text-gray-600 dark:text-gray-400">Chunks created:</span>
                    <span className="font-medium text-perplexity-600 dark:text-perplexity-400">
                      {pdf.chunks_created}
                    </span>
                  </div>
                )}
                
                {pdf.message && pdf.message !== `PDF processed successfully! Created ${pdf.chunks_created} chunks.` && (
                  <p className="text-body-xs text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-dark-600 p-2 rounded">
                    {pdf.message}
                  </p>
                )}
              </div>

              {/* Action buttons */}
              <div className="flex items-center justify-end space-x-2 mt-3 pt-2 border-t border-gray-100 dark:border-dark-600">
                <button 
                  onClick={() => handleShowDetails(pdf)}
                  className="text-body-xs text-perplexity-600 dark:text-perplexity-400 hover:text-perplexity-700 dark:hover:text-perplexity-300 font-medium disabled:opacity-50"
                  disabled={removing[index]}
                >
                  View Details
                </button>
                <span className="text-gray-300 dark:text-dark-600">•</span>
                <button 
                  onClick={() => handleRemoveFile(index, pdf.filename)}
                  className="text-body-xs text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 font-medium disabled:opacity-50"
                  disabled={removing[index]}
                >
                  {removing[index] ? 'Removing...' : 'Remove'}
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Summary stats */}
      {uploadedPDFs.length > 0 && (
        <div className="mt-4 p-3 bg-gray-50 dark:bg-dark-800 rounded-lg">
          <div className="flex items-center justify-between text-body-xs">
            <span className="text-gray-600 dark:text-gray-400">Total chunks:</span>
            <span className="font-medium text-perplexity-600 dark:text-perplexity-400">
              {uploadedPDFs.reduce((total, pdf) => total + (pdf.chunks_created || 0), 0)}
            </span>
          </div>
          <div className="flex items-center justify-between text-body-xs mt-1">
            <span className="text-gray-600 dark:text-gray-400">Ready for chat:</span>
            <span className="font-medium text-green-600 dark:text-green-400">
              {uploadedPDFs.filter(pdf => pdf.status === 'success').length} file{uploadedPDFs.filter(pdf => pdf.status === 'success').length !== 1 ? 's' : ''}
            </span>
          </div>
        </div>
      )}

      {/* Clear all button */}
      {uploadedPDFs.length > 1 && (
        <div className="mt-3">
          <button 
            onClick={() => {
              if (window.confirm(`Remove all ${uploadedPDFs.length} files?`)) {
                setUploadedPDFs([])
              }
            }}
            className="w-full text-body-xs text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 py-2 border border-red-200 dark:border-red-800 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
          >
            Clear All Files
          </button>
        </div>
      )}
    </div>
  )
}

export default PdfList
