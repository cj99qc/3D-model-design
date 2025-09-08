import axios from 'axios'

// API base URL - adjust based on environment
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 600000, // 10 minutes for model generation
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('API Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message)
    
    // Handle common errors
    if (error.response?.status === 503) {
      throw new Error('Service temporarily unavailable. Please try again later.')
    } else if (error.response?.status === 500) {
      throw new Error('Generation failed. Please check your prompt and try again.')
    } else if (error.code === 'ECONNABORTED') {
      throw new Error('Request timed out. Model generation may take up to 10 minutes.')
    }
    
    throw error
  }
)

// API functions

/**
 * Check API health status
 */
export const checkHealth = async () => {
  try {
    const response = await api.get('/health')
    return response.data
  } catch (error) {
    throw new Error('Backend service is not available')
  }
}

/**
 * Get available style presets
 */
export const getStylePresets = async () => {
  const response = await api.get('/presets')
  return response.data.presets
}

/**
 * Generate a single 3D model from text prompt
 */
export const generateModel = async (params) => {
  const {
    prompt,
    style_preset = 'Kerala_contemporary',
    scale = 1.0,
    roof_slope = 30.0,
    eave_depth = 1.2,
    max_vertices = 100000
  } = params
  
  const response = await api.post('/generate', {
    prompt,
    style_preset,
    scale,
    roof_slope,
    eave_depth,
    max_vertices
  })
  
  return response.data
}

/**
 * Generate multiple variants of a base prompt
 */
export const generateVariants = async (params) => {
  const {
    base_prompt,
    style_preset = 'Kerala_contemporary',
    count = 3,
    scale = 1.0,
    roof_slope = 30.0,
    eave_depth = 1.2
  } = params
  
  const response = await api.post('/variants', {
    base_prompt,
    style_preset,
    count,
    scale,
    roof_slope,
    eave_depth
  })
  
  return response.data
}

/**
 * Generate model using parametric floorplan approach
 */
export const generateParametricModel = async (params) => {
  const {
    program,
    style_preset = 'Kerala_contemporary',
    plot_dimensions = null,
    orientation = 'south',
    scale = 1.0
  } = params
  
  const response = await api.post('/parametric', {
    program,
    style_preset,
    plot_dimensions,
    orientation,
    scale
  })
  
  return response.data
}

/**
 * Get model file URL
 */
export const getModelUrl = (modelId) => {
  return `${API_BASE_URL}/models/${modelId}`
}

/**
 * Download model in specified format
 */
export const downloadModel = async (modelId, format = 'gltf') => {
  const response = await api.get(`/models/${modelId}/download/${format}`, {
    responseType: 'blob'
  })
  
  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', `${modelId}.${format}`)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
  
  return true
}

/**
 * Utility function to convert model path to full URL
 */
export const getFullModelUrl = (modelPath) => {
  if (!modelPath) return null
  
  // If it's already a full URL, return as is
  if (modelPath.startsWith('http')) {
    return modelPath
  }
  
  // If it's a relative path, prepend base URL
  return `${API_BASE_URL}${modelPath.startsWith('/') ? '' : '/'}${modelPath}`
}

/**
 * Preset management functions (for future implementation)
 */

export const savePreset = async (preset) => {
  // TODO: Implement when backend preset CRUD is ready
  console.log('Save preset functionality not yet implemented:', preset)
  return Promise.resolve({ id: Date.now(), ...preset })
}

export const loadPresets = async () => {
  // TODO: Implement when backend preset CRUD is ready
  console.log('Load presets functionality not yet implemented')
  return Promise.resolve([])
}

export const deletePreset = async (presetId) => {
  // TODO: Implement when backend preset CRUD is ready
  console.log('Delete preset functionality not yet implemented:', presetId)
  return Promise.resolve(true)
}

/**
 * Error handling utilities
 */

export const handleApiError = (error) => {
  if (error.response) {
    // Server responded with error status
    const message = error.response.data?.detail || error.response.data?.error || error.message
    return new Error(message)
  } else if (error.request) {
    // Network error
    return new Error('Network error. Please check your connection and try again.')
  } else {
    // Other error
    return new Error(error.message || 'An unexpected error occurred')
  }
}

/**
 * Development/testing utilities
 */

export const createMockModel = () => {
  return {
    model_id: `mock_${Date.now()}`,
    model_paths: ['/static/mock_model.gltf'],
    generation_time: 45.5,
    vertex_count: 25000,
    status: 'completed'
  }
}

export const createMockVariants = () => {
  return {
    base_model_id: `mock_base_${Date.now()}`,
    variant_paths: [
      '/static/mock_variant_1.gltf',
      '/static/mock_variant_2.gltf',
      '/static/mock_variant_3.gltf'
    ],
    generation_time: 125.8,
    variants_info: [
      { variant_id: 'var_1', modifier: 'heavier timber', prompt: 'Kerala house, heavier timber' },
      { variant_id: 'var_2', modifier: 'stone accent', prompt: 'Kerala house, stone accent' },
      { variant_id: 'var_3', modifier: 'minimal glass', prompt: 'Kerala house, minimal glass' }
    ],
    status: 'completed'
  }
}

export default api
