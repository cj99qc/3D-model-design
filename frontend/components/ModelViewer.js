import React, { useState, useRef } from 'react'
import { Canvas } from '@react-three/fiber'
import { OrbitControls, useGLTF, Environment, Grid, Stats } from '@react-three/drei'
import { Suspense } from 'react'

// Loading component
function LoadingSpinner() {
  return (
    <div className="flex items-center justify-center h-full">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
    </div>
  )
}

// Error boundary for 3D models
function ModelErrorBoundary({ children, fallback }) {
  const [hasError, setHasError] = useState(false)
  
  if (hasError) {
    return fallback || <div className="p-4 text-red-500">Failed to load 3D model</div>
  }
  
  return (
    <div onError={() => setHasError(true)}>
      {children}
    </div>
  )
}

// 3D Model component
function Model({ modelPath, scale = 1, position = [0, 0, 0] }) {
  const { scene } = useGLTF(modelPath)
  
  // Clone the scene to avoid issues with multiple instances
  const clonedScene = scene.clone()
  
  return (
    <primitive 
      object={clonedScene} 
      scale={[scale, scale, scale]}
      position={position}
    />
  )
}

// Ground plane component
function Ground() {
  return (
    <Grid
      position={[0, -0.01, 0]}
      args={[50, 50]}
      cellSize={1}
      cellThickness={0.5}
      cellColor={'#6f6f6f'}
      sectionSize={10}
      sectionThickness={1}
      sectionColor={'#9d4b4b'}
      fadeDistance={30}
      fadeStrength={1}
      followCamera={false}
      infiniteGrid={true}
    />
  )
}

// Main ModelViewer component
export default function ModelViewer({ 
  modelPath, 
  width = "100%", 
  height = "400px",
  showStats = false,
  showGrid = true,
  enableControls = true,
  cameraPosition = [10, 10, 10],
  modelScale = 1,
  className = ""
}) {
  const [isLoading, setIsLoading] = useState(true)
  const [hasError, setHasError] = useState(false)
  const canvasRef = useRef()
  
  if (!modelPath) {
    return (
      <div 
        className={`flex items-center justify-center bg-gray-100 border-2 border-dashed border-gray-300 ${className}`}
        style={{ width, height }}
      >
        <div className="text-gray-500 text-center">
          <div className="text-4xl mb-2">🏠</div>
          <div>No model loaded</div>
        </div>
      </div>
    )
  }
  
  return (
    <div 
      className={`relative bg-gradient-to-b from-blue-50 to-blue-100 border border-gray-200 rounded-lg overflow-hidden ${className}`}
      style={{ width, height }}
    >
      {/* Loading overlay */}
      {isLoading && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-white bg-opacity-75">
          <LoadingSpinner />
        </div>
      )}
      
      {/* Error overlay */}
      {hasError && (
        <div className="absolute inset-0 z-10 flex items-center justify-center bg-red-50">
          <div className="text-red-500 text-center">
            <div className="text-2xl mb-2">⚠️</div>
            <div>Failed to load 3D model</div>
            <div className="text-sm mt-1">Check console for details</div>
          </div>
        </div>
      )}
      
      {/* Three.js Canvas */}
      <Canvas
        ref={canvasRef}
        camera={{ position: cameraPosition, fov: 50 }}
        onCreated={() => setIsLoading(false)}
        onError={() => {
          setHasError(true)
          setIsLoading(false)
        }}
      >
        {/* Lighting */}
        <ambientLight intensity={0.4} />
        <directionalLight 
          position={[10, 10, 5]} 
          intensity={1}
          castShadow
          shadow-mapSize-width={2048}
          shadow-mapSize-height={2048}
        />
        <directionalLight 
          position={[-10, 10, -5]} 
          intensity={0.3}
        />
        
        {/* Environment */}
        <Environment preset="city" background={false} />
        
        {/* Ground grid */}
        {showGrid && <Ground />}
        
        {/* 3D Model */}
        <Suspense fallback={null}>
          <ModelErrorBoundary>
            <Model 
              modelPath={modelPath} 
              scale={modelScale}
              position={[0, 0, 0]}
            />
          </ModelErrorBoundary>
        </Suspense>
        
        {/* Controls */}
        {enableControls && (
          <OrbitControls
            enablePan={true}
            enableZoom={true}
            enableRotate={true}
            minDistance={5}
            maxDistance={50}
            minPolarAngle={0}
            maxPolarAngle={Math.PI / 2}
          />
        )}
        
        {/* Performance stats */}
        {showStats && <Stats />}
      </Canvas>
      
      {/* Model info overlay */}
      <div className="absolute top-2 left-2 bg-black bg-opacity-50 text-white text-xs px-2 py-1 rounded">
        3D Model Viewer
      </div>
      
      {/* Controls help */}
      <div className="absolute bottom-2 right-2 bg-black bg-opacity-50 text-white text-xs px-2 py-1 rounded">
        🖱️ Rotate • 🔍 Zoom • ✋ Pan
      </div>
    </div>
  )
}

// Multiple model viewer for variants
export function VariantViewer({ models = [], onModelSelect = null }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {models.map((model, index) => (
        <div key={index} className="relative">
          <ModelViewer
            modelPath={model.path}
            height="300px"
            showStats={false}
            cameraPosition={[8, 8, 8]}
            modelScale={0.8}
            className="cursor-pointer hover:shadow-lg transition-shadow"
            onClick={() => onModelSelect && onModelSelect(model)}
          />
          <div className="absolute top-2 left-2 bg-blue-500 text-white text-xs px-2 py-1 rounded">
            Variant {index + 1}
          </div>
          {model.modifier && (
            <div className="absolute bottom-2 left-2 bg-black bg-opacity-75 text-white text-xs px-2 py-1 rounded">
              {model.modifier}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}

// Preload GLTF models for better performance
useGLTF.preload = (path) => {
  if (typeof path === 'string') {
    useGLTF(path)
  }
}
