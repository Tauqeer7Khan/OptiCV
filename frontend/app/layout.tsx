import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'AI Resume Analyzer',
  description: 'Enterprise-grade Resume Optimization Platform',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} bg-background text-foreground antialiased`}>
        {/* Navigation bar goes here */}
        <nav className="w-full h-16 border-b border-gray-800 flex items-center px-6">
          <div className="font-bold text-xl tracking-tight">AI Resume Analyzer</div>
          <div className="ml-auto flex gap-4">
            <button className="text-sm font-medium hover:text-gray-300">Dashboard</button>
            <button className="text-sm font-medium hover:text-gray-300">Upgrade to Pro</button>
          </div>
        </nav>
        <main>{children}</main>
      </body>
    </html>
  )
}
