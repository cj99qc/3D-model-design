import React, { useState, useEffect } from 'react'
import Head from 'next/head'
import { Toaster, toast } from 'react-hot-toast'
import ModelViewer, { VariantViewer } from '../components/ModelViewer'
import { 
  generateModel, 
  generateVariants, 
  generateParametricModel,
  getStylePresets,
  checkHealth,
  downloadModel,
  getFullModelUrl,
  handleApiError
} from '../lib/api'

// Pre-built prompt templates
const PROMPT_TEMPLATES = [
  "Two-storey 240 sqm contemporary Kerala house with pitched clay-tile roof and deep eaves, large shaded verandah, inner courtyard, laterite accent walls, timber louvers, open-plan living facing south, minimalist modern details.",
  "Program: 4 bedrooms (1 master), open kitchen-living-dining, 2-car covered parking. Plot: 12m x 30m, facing east. Style: Kerala contemporary; include sloped roof and generous overhangs for monsoon.",
  "Single-storey traditional Kerala house with wooden pillars, sloped tile roof, central courtyard, carved wooden details, and natural ventilation for tropical climate."
]

export default function Home() {
  // State management
  const [prompt, setPrompt] = useState('')
  const [stylePreset, setStylePreset] = useState('Kerala_contemporary')
  const [scale, setScale] = useState(1.0)
  const [roofSlope, setRoofSlope] = useState(30.0)
  const [eaveDepth, setEaveDepth] = useState(1.2)
  
  const [generatedModel, setGeneratedModel] = useState(null)
  const [generatedVariants, setGeneratedVariants] = useState([])
  const [parametricModel, setParametricModel] = useState(null)
  
  const [isGenerating, setIsGenerating] = useState(false)
  const [generatingVariants, setGeneratingVariants] = useState(false)
  const [generatingParametric, setGeneratingParametric] = useState(false)
  
  const [stylePresets, setStylePresets] = useState({})
  const [backendStatus, setBackendStatus] = useState(null)
  
  const [activeTab, setActiveTab] = useState('single') // 'single', 'variants', 'parametric'
  const [selectedModel, setSelectedModel] = useState(null)
  
  // Load style presets and check backend health
  useEffect(() => {
    const loadInitialData = async () => {
      try {
        const [presets, health] = await Promise.all([
          getStylePresets(),
          checkHealth()
        ])
        setStylePresets(presets)
        setBackendStatus(health)
        toast.success('Backend connected successfully')
      } catch (error) {
        console.error('Failed to load initial data:', error)
        toast.error('Backend not available - using demo mode')
        setBackendStatus({ status: 'offline' })
      }
    }
    
    loadInitialData()
  }, [])
  
  // Handle single model generation
  const handleGenerateModel = async () => {
    if (!prompt.trim()) {
      toast.error('Please enter a prompt')
      return
    }
    
    setIsGenerating(true)
    setGeneratedModel(null)
    
    try {
      toast.loading('Generating 3D model...', { duration: 2000 })
      
      const result = await generateModel({
        prompt,
        style_preset: stylePreset,
        scale,
        roof_slope: roofSlope,
        eave_depth: eaveDepth
      })
      
      setGeneratedModel(result)
      setSelectedModel(result)
      toast.success(`Model generated in ${result.generation_time.toFixed(1)}s`)
      
    } catch (error) {
      const apiError = handleApiError(error)
      toast.error(apiError.message)
      console.error('Generation failed:', error)
    } finally {
      setIsGenerating(false)
    }
  }
  
  // Handle variant generation
  const handleGenerateVariants = async () => {
    if (!prompt.trim()) {
      toast.error('Please enter a base prompt')
      return
    }
    
    setGeneratingVariants(true)
    setGeneratedVariants([])
    
    try {
      toast.loading('Generating 3 variants...', { duration: 3000 })
      
      const result = await generateVariants({
        base_prompt: prompt,
        style_preset: stylePreset,
        count: 3,
        scale,
        roof_slope: roofSlope,
        eave_depth: eaveDepth
      })
      
      // Transform variant data for display
      const variants = result.variant_paths.map((path, index) => ({
        path: getFullModelUrl(path),
        modifier: result.variants_info[index]?.modifier || `Variant ${index + 1}`,
        id: result.variants_info[index]?.variant_id || `var_${index}`
      }))
      
      setGeneratedVariants(variants)
      toast.success(`${variants.length} variants generated in ${result.generation_time.toFixed(1)}s`)
      
    } catch (error) {
      const apiError = handleApiError(error)
      toast.error(apiError.message)
      console.error('Variant generation failed:', error)
    } finally {
      setGeneratingVariants(false)
    }
  }
  
  // Handle parametric generation
  const handleGenerateParametric = async () => {
    if (!prompt.trim()) {
      toast.error('Please enter a program description')
      return
    }
    
    setGeneratingParametric(true)
    setParametricModel(null)
    
    try {
      toast.loading('Generating parametric model...', { duration: 3000 })
      
      const result = await generateParametricModel({
        program: prompt,
        style_preset: stylePreset,
        scale
      })
      
      setParametricModel(result)
      toast.success(`Parametric model generated in ${result.generation_time.toFixed(1)}s`)
      
    } catch (error) {
      const apiError = handleApiError(error)
      toast.error(apiError.message)
      console.error('Parametric generation failed:', error)
    } finally {
      setGeneratingParametric(false)
    }
  }
  
  // Handle model download
  const handleDownload = async (modelId, format = 'gltf') => {
    try {
      await downloadModel(modelId, format)
      toast.success(`Model downloaded as ${format.toUpperCase()}`)
    } catch (error) {
      toast.error('Download failed')
      console.error('Download error:', error)
    }
  }
  
  // Handle template selection
  const handleTemplateSelect = (template) => {
    setPrompt(template)
    toast.success('Template loaded')
  }
  
  return (
    <div className="min-h-screen bg-gray-50">
      <Head>
        <title>Text-to-3D Architecture Design</title>
        <meta name="description" content="Generate 3D house models from text prompts" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <Toaster position="top-right" />
      
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Text-to-3D Architecture Designer
              </h1>
              <p className="text-gray-600">Generate Kerala-style houses from text prompts</p>
            </div>
            <div className="flex items-center space-x-4">
              {/* Backend status indicator */}
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${
                  backendStatus?.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'
                }`}></div>
                <span className="text-sm text-gray-600">
                  {backendStatus?.status === 'healthy' ? 'Connected' : 'Offline'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>
      
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Control Panel */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-sm border p-6">
              <h2 className="text-lg font-semibold mb-4">Generation Controls</h2>
              
              {/* Tab selector */}
              <div className="flex space-x-1 mb-6 bg-gray-100 rounded-lg p-1">
                {[
                  { id: 'single', label: 'Single' },
                  { id: 'variants', label: 'Variants' },
                  { id: 'parametric', label: 'Parametric' }
                ].map(tab => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex-1 py-2 px-3 rounded-md text-sm font-medium transition-colors ${
                      activeTab === tab.id 
                        ? 'bg-white text-blue-600 shadow-sm' 
                        : 'text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
              
              {/* Prompt input */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  {activeTab === 'parametric' ? 'Program Description' : 'Prompt'}
                </label>
                <textarea
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  placeholder={
                    activeTab === 'parametric' 
                      ? "4 bedrooms, 240 sqm, 2-car parking, facing east"
                      : "Describe your dream Kerala house..."
                  }
                  className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  rows={4}
                />
              </div>
              
              {/* Template buttons */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Quick Templates
                </label>
                <div className="space-y-2">
                  {PROMPT_TEMPLATES.map((template, index) => (
                    <button
                      key={index}
                      onClick={() => handleTemplateSelect(template)}
                      className="w-full text-left p-2 text-xs bg-gray-50 hover:bg-gray-100 rounded border transition-colors"
                    >
                      Template {index + 1}: {template.substring(0, 50)}...
                    </button>
                  ))}
                </div>
              </div>
              
              {/* Style preset */}
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Style Preset
                </label>
                <select
                  value={stylePreset}
                  onChange={(e) => setStylePreset(e.target.value)}
                  className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
                >
                  {Object.keys(stylePresets).map(preset => (
                    <option key={preset} value={preset}>
                      {preset.replace('_', ' ')}
                    </option>
                  ))}
                </select>
              </div>
              
              {/* Parameter controls */}
              <div className="grid grid-cols-1 gap-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Scale: {scale.toFixed(1)}
                  </label>
                  <input
                    type="range"
                    min="0.5"
                    max="2.0"
                    step="0.1"
                    value={scale}
                    onChange={(e) => setScale(parseFloat(e.target.value))}
                    className="w-full"
                  />
                </div>
                
                {activeTab !== 'parametric' && (
                  <>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Roof Slope: {roofSlope.toFixed(0)}°
                      </label>
                      <input
                        type="range"
                        min="10"
                        max="60"
                        step="5"
                        value={roofSlope}
                        onChange={(e) => setRoofSlope(parseFloat(e.target.value))}
                        className="w-full"
                      />
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Eave Depth: {eaveDepth.toFixed(1)}m
                      </label>
                      <input
                        type="range"
                        min="0.5"
                        max="3.0"
                        step="0.1"
                        value={eaveDepth}
                        onChange={(e) => setEaveDepth(parseFloat(e.target.value))}
                        className="w-full"
                      />
                    </div>
                  </>
                )}
              </div>
              
              {/* Generate buttons */}
              <div className="space-y-3">
                {activeTab === 'single' && (
                  <button
                    onClick={handleGenerateModel}
                    disabled={isGenerating || !prompt.trim()}
                    className="w-full bg-blue-600 text-white py-3 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                  >
                    {isGenerating ? 'Generating...' : 'Generate Model'}
                  </button>
                )}
                
                {activeTab === 'variants' && (
                  <button
                    onClick={handleGenerateVariants}
                    disabled={generatingVariants || !prompt.trim()}
                    className="w-full bg-green-600 text-white py-3 px-4 rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                  >
                    {generatingVariants ? 'Generating Variants...' : 'Generate 3 Variants'}
                  </button>
                )}
                
                {activeTab === 'parametric' && (
                  <button
                    onClick={handleGenerateParametric}
                    disabled={generatingParametric || !prompt.trim()}
                    className="w-full bg-purple-600 text-white py-3 px-4 rounded-md hover:bg-purple-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                  >
                    {generatingParametric ? 'Generating Parametric...' : 'Generate from Program'}
                  </button>
                )}
              </div>
              
              {/* Download buttons */}
              {selectedModel && (
                <div className="mt-4 pt-4 border-t">
                  <h3 className="text-sm font-medium text-gray-700 mb-2">Download Model</h3>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => handleDownload(selectedModel.model_id, 'gltf')}
                      className="flex-1 bg-gray-600 text-white py-2 px-3 rounded text-sm hover:bg-gray-700 transition-colors"
                    >
                      glTF
                    </button>
                    <button
                      onClick={() => handleDownload(selectedModel.model_id, 'obj')}
                      className="flex-1 bg-gray-600 text-white py-2 px-3 rounded text-sm hover:bg-gray-700 transition-colors"
                    >
                      OBJ
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
          
          {/* 3D Viewer Panel */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-sm border">
              <div className="p-4 border-b">
                <h2 className="text-lg font-semibold">3D Preview</h2>
              </div>
              
              <div className="p-4">
                {/* Single model view */}
                {activeTab === 'single' && (
                  <div>
                    {generatedModel ? (
                      <div>
                        <ModelViewer
                          modelPath={getFullModelUrl(generatedModel.model_paths[0])}
                          height="500px"
                          showStats={true}
                          cameraPosition={[15, 15, 15]}
                        />
                        <div className="mt-4 grid grid-cols-2 gap-4 text-sm text-gray-600">
                          <div>Generation Time: {generatedModel.generation_time.toFixed(1)}s</div>
                          <div>Vertices: {generatedModel.vertex_count.toLocaleString()}</div>
                        </div>
                      </div>
                    ) : (
                      <div className="h-96 flex items-center justify-center bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
                        <div className="text-center text-gray-500">
                          <div className="text-4xl mb-2">🏠</div>
                          <div>Generate a model to see it here</div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
                
                {/* Variants view */}
                {activeTab === 'variants' && (
                  <div>
                    {generatedVariants.length > 0 ? (
                      <VariantViewer
                        models={generatedVariants}
                        onModelSelect={setSelectedModel}
                      />
                    ) : (
                      <div className="h-96 flex items-center justify-center bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
                        <div className="text-center text-gray-500">
                          <div className="text-4xl mb-2">🏘️</div>
                          <div>Generate variants to see them here</div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
                
                {/* Parametric view */}
                {activeTab === 'parametric' && (
                  <div>
                    {parametricModel ? (
                      <div className="space-y-4">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          {/* Floorplan */}
                          <div>
                            <h3 className="text-sm font-medium text-gray-700 mb-2">Generated Floorplan</h3>
                            <div className="border rounded-lg overflow-hidden">
                              <img
                                src={getFullModelUrl(parametricModel.floorplan_path)}
                                alt="Generated floorplan"
                                className="w-full h-64 object-contain bg-white"
                              />
                            </div>
                          </div>
                          
                          {/* 3D Model */}
                          <div>
                            <h3 className="text-sm font-medium text-gray-700 mb-2">3D Building Shell</h3>
                            <ModelViewer
                              modelPath={getFullModelUrl(parametricModel.model_path)}
                              height="256px"
                              showStats={false}
                              cameraPosition={[12, 12, 12]}
                            />
                          </div>
                        </div>
                        
                        {/* Room info */}
                        <div className="bg-gray-50 p-4 rounded-lg">
                          <h3 className="text-sm font-medium text-gray-700 mb-2">Room Layout</h3>
                          <div className="text-sm text-gray-600">
                            Generation Time: {parametricModel.generation_time.toFixed(1)}s
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="h-96 flex items-center justify-center bg-gray-50 rounded-lg border-2 border-dashed border-gray-300">
                        <div className="text-center text-gray-500">
                          <div className="text-4xl mb-2">📐</div>
                          <div>Generate a parametric model to see floorplan and 3D view</div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
