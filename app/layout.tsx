import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'InstaGrants - AI-Powered Grant Writing',
  description: 'Automate your grant writing process with AI-powered assistance based on expert methodology from Dewlyn Nonprofit Services',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50">
        {children}
      </body>
    </html>
  );
}
