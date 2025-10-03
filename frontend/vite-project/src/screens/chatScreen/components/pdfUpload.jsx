import { useState } from 'react'
import apiService from '../../../services/apiService'

const PdfUpload = ({ setUploadedPDFs, selectedLLM }) => {
  const [isUploading, setIsUploading] = useState(false)
  const [selectedFiles, setSelectedFiles] = useState([])
  const [errors, setErrors] = useState([])
  const [isDragOver, setIsDragOver] = useState(false)
  const [uploadProgress, setUploadProgress] = useState({})

  // Previous validation and utility functions remain the same
  const validateFiles = (files) => {
    const validFiles = []
    const newErrors = []
    const maxSize = 10 * 1024 * 1024 // 10MB

    Array.from(files).forEach(file => {
      if (file.type !== 'application/pdf') {
        newErrors.push(`${file.name}: Only PDF files are allowed`)
        return
      }

      if (file.size > maxSize) {
        newErrors.push(`${file.name}: File size too large (max 10MB)`)
        return
      }

      if (selectedFiles.some(f => f.name === file.name && f.size === file.size)) {
        newErrors.push(`${file.name}: File already selected`)
        return
      }

      validFiles.push(file)
    })

    return { validFiles, errors: newErrors }
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  // Handle file upload to backend
  const handleUpload = async () => {
  if (selectedFiles.length === 0) return

  setIsUploading(true)
  setErrors([])
  
  const uploadResults = []
  const uploadErrors = []

  // Upload files one by one
  for (let i = 0; i < selectedFiles.length; i++) {
    const file = selectedFiles[i]
    
    try {
      // Update progress
      setUploadProgress(prev => ({
        ...prev,
        [file.name]: 'uploading'
      }))

      // Upload to backend with LLM type
      const result = await apiService.uploadPDF(file, selectedLLM)
      
      // Success
      setUploadProgress(prev => ({
        ...prev,
        [file.name]: 'success'
      }))

      uploadResults.push({
        ...result,
        file: file
      })

    } catch (error) {
      // Error
      setUploadProgress(prev => ({
        ...prev,
        [file.name]: 'error'
      }))

      uploadErrors.push(`${file.name}: ${error.message}`)
    }
  }

  // Update parent component with successful uploads
  if (uploadResults.length > 0) {
    setUploadedPDFs(prev => [...prev, ...uploadResults])
    
    // Clear successful files from selected list
    const successfulFileNames = uploadResults.map(r => r.file.name)
    setSelectedFiles(prev => 
      prev.filter(file => !successfulFileNames.includes(file.name))
    )
  }

  // Show any errors
  if (uploadErrors.length > 0) {
    setErrors(uploadErrors)
  }

  setIsUploading(false)
  
  // Clear progress after a delay
  setTimeout(() => {
    setUploadProgress({})
  }, 3000)
}

  // Previous drag/drop handlers remain the same
  const handleFiles = (files) => {
    const { validFiles, errors: validationErrors } = validateFiles(files)
    setSelectedFiles(prev => [...prev, ...validFiles])
    setErrors(validationErrors)
  }

  const handleFileSelect = (e) => {
    const files = e.target.files
    if (files && files.length > 0) {
      handleFiles(files)
      e.target.value = ''
    }
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(true)
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)

    const files = e.dataTransfer.files
    if (files && files.length > 0) {
      handleFiles(files)
    }
  }

  const removeFile = (indexToRemove) => {
    setSelectedFiles(prev => prev.filter((_, index) => index !== indexToRemove))
  }

  return (
    <div className="card mb-4">
      {/* <h3 className="text-body-md font-medium mb-3">Upload PDF</h3> */}
      
      {/* Drag & drop area (same as before) */}
      <div 
        className={`border-2 border-dashed rounded-lg p-6 text-center transition-all duration-200 ${
          isDragOver 
            ? 'border-perplexity-500 bg-perplexity-50 dark:bg-perplexity-900/20' 
            : 'border-gray-300 dark:border-dark-600'
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        {isDragOver ? (
          <div className="text-perplexity-600 dark:text-perplexity-400">
            <p className="text-body-md font-medium mb-2">📄 Drop PDF files here</p>
            <p className="text-body-sm">Release to upload</p>
          </div>
        ) : (
          <div>
            <p className="text-body-sm text-gray-600 dark:text-gray-400 mb-3">
              Drag & drop PDF files here, or click to choose
            </p>
            <p className="text-body-xs text-gray-500 dark:text-gray-500 mb-3">
              Maximum file size: 10MB each
            </p>
            
            <input
              type="file"
              accept=".pdf"
              multiple
              onChange={handleFileSelect}
              className="hidden"
              id="pdf-upload"
            />
            
            <label
              htmlFor="pdf-upload"
              className="btn-secondary cursor-pointer"
            >
              Choose Files
            </label>
          </div>
        )}
      </div>

      {/* Error messages */}
      {errors.length > 0 && (
        <div className="mt-3 space-y-1">
          {errors.map((error, index) => (
            <p key={index} className="text-body-sm text-red-500">
              ⚠️ {error}
            </p>
          ))}
        </div>
      )}

      {/* Selected files with upload progress */}
      {selectedFiles.length > 0 && (
        <div className="mt-4">
          <h4 className="text-body-sm font-medium mb-2">Selected Files ({selectedFiles.length})</h4>
          <div className="space-y-2 max-h-32 overflow-y-auto">
            {selectedFiles.map((file, index) => (
              <div key={index} className="flex items-center justify-between bg-gray-50 dark:bg-dark-700 p-2 rounded">
                <div className="flex-1">
                  <p className="text-body-sm font-medium truncate">{file.name}</p>
                  <p className="text-body-xs text-gray-500">{formatFileSize(file.size)}</p>
                  
                  {/* Upload progress indicator */}
                  {uploadProgress[file.name] && (
                    <div className="flex items-center mt-1">
                      {uploadProgress[file.name] === 'uploading' && (
                        <span className="text-body-xs text-perplexity-500">📤 Uploading...</span>
                      )}
                      {uploadProgress[file.name] === 'success' && (
                        <span className="text-body-xs text-green-500">✅ Uploaded!</span>
                      )}
                      {uploadProgress[file.name] === 'error' && (
                        <span className="text-body-xs text-red-500">❌ Failed</span>
                      )}
                    </div>
                  )}
                </div>
                <button
                  onClick={() => removeFile(index)}
                  className="text-red-500 hover:text-red-700 ml-2"
                  disabled={isUploading}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
          
          {/* Upload button */}
          <button 
            className="btn-primary w-full mt-3"
            disabled={isUploading}
            onClick={handleUpload}
          >
            {isUploading ? 'Uploading...' : `Upload ${selectedFiles.length} File(s)`}
          </button>
        </div>
      )}
    </div>
  )
}

export default PdfUpload