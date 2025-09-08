/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  
  // Enable experimental features for 3D models
  experimental: {
    esmExternals: false,
  },
  
  // Configure for static file serving
  trailingSlash: false,
  
  // Asset optimization
  images: {
    unoptimized: true, // Disable image optimization for static export
  },
  
  // Webpack configuration for Three.js and other 3D libraries
  webpack: (config, { isServer }) => {
    // Handle Three.js modules
    config.module.rules.push({
      test: /\.(glsl|vs|fs|vert|frag)$/,
      use: ['raw-loader', 'glslify-loader'],
    })
    
    // Handle 3D model files
    config.module.rules.push({
      test: /\.(gltf|glb|obj|fbx|dae)$/,
      type: 'asset/resource',
    })
    
    // Fix for server-side rendering with Three.js
    if (isServer) {
      config.externals = [...config.externals, 'three']
    }
    
    return config
  },
  
  // Environment variables
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  
  // Headers for CORS and security
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          {
            key: 'X-Frame-Options',
            value: 'DENY',
          },
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff',
          },
          {
            key: 'Referrer-Policy',
            value: 'origin-when-cross-origin',
          },
        ],
      },
    ]
  },
}

module.exports = nextConfig
