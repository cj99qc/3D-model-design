import '../styles/globals.css'
import Head from 'next/head'

function MyApp({ Component, pageProps }) {
  return (
    <>
      <Head>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="description" content="Generate 3D architecture models from text prompts" />
        <meta name="keywords" content="3D, architecture, AI, Kerala, house design, text-to-3D" />
        <meta name="author" content="Text-to-3D Architecture App" />
        
        {/* Open Graph tags */}
        <meta property="og:title" content="Text-to-3D Architecture Designer" />
        <meta property="og:description" content="Generate Kerala-style 3D house models from text prompts using AI" />
        <meta property="og:type" content="website" />
        
        {/* Favicon and app icons */}
        <link rel="icon" href="/favicon.ico" />
        <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
        <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png" />
        <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png" />
        
        {/* Preconnect to external resources */}
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="true" />
        
        {/* Google Fonts */}
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Fira+Code:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </Head>
      
      <Component {...pageProps} />
    </>
  )
}

export default MyApp
