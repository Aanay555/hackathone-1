import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import { UserMenu } from '@/components/UserMenu';
import { AuthModal } from '@/components/auth/AuthModal';
import { ChatSidebar } from '@/components/chat/ChatSidebar';
import { SelectableContent } from '@/components/SelectableContent';
import { MarkdownRenderer } from '@/components/MarkdownRenderer';
import { apiService } from '@/lib/api';

interface ChapterContent {
  id: string;
  filename: string;
  metadata: {
    title: string;
    difficulty?: string;
    estimated_read_time?: string;
    learning_objectives?: string[];
    keywords?: string[];
  };
  content: string;
}

// Map numeric IDs to chapter file IDs
const ID_MAP: { [key: string]: string } = {
  '1': '01-introduction-to-robot-kinematics',
  '2': '02-motion-planning-and-collision-avoidance',
  '3': '03-sensor-technology-and-fusion',
  '4': '04-control-systems-for-robotic-manipulators',
  '5': '05-artificial-intelligence-in-robotics',
};

export default function ChapterDetail() {
  const router = useRouter();
  const { id } = router.query;
  const [chapter, setChapter] = useState<ChapterContent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);

  useEffect(() => {
    if (!id) return;

    const fetchChapter = async () => {
      try {
        setLoading(true);

        // Get list of all chapters first
        try {
          const listResponse = await apiService.chapters.listChapters();
          // Future use: chapter list fetched for navigation
          console.log('Chapters available:', listResponse.data.chapters.length);
        } catch (err) {
          console.warn('Failed to fetch chapter list:', err);
        }

        // Map the ID or use directly if it's already a file ID
        const chapterId = ID_MAP[id as string] || (id as string);

        const response = await apiService.chapters.getChapter(chapterId);
        setChapter(response.data);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch chapter:', err);
        setError('Failed to load chapter. Make sure the backend is running at http://localhost:8000');
        setChapter(null);
      } finally {
        setLoading(false);
      }
    };

    fetchChapter();
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <Link href="/" className="flex items-center text-2xl font-bold text-indigo-600">
                📚 Textbook Generation
              </Link>
              <UserMenu onLoginClick={() => setShowAuthModal(true)} />
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <p className="text-gray-600">Loading chapter...</p>
        </main>
        <AuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
          onSuccess={() => setShowAuthModal(false)}
        />
      </div>
    );
  }

  if (error || !chapter) {
    return (
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <Link href="/" className="flex items-center text-2xl font-bold text-indigo-600">
                📚 Textbook Generation
              </Link>
              <UserMenu onLoginClick={() => setShowAuthModal(true)} />
            </div>
          </div>
        </nav>
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="bg-white rounded-lg shadow p-8">
            <p className="text-red-600 mb-4">{error || 'Chapter not found'}</p>
            <Link href="/chapters" className="text-indigo-600 hover:text-indigo-700">
              ← Back to Chapters
            </Link>
          </div>
        </main>
        <AuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
          onSuccess={() => setShowAuthModal(false)}
        />
      </div>
    );
  }

  // Get the chapter ID for chat (use filename stem)
  const chapterId = chapter.id;

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <nav className="bg-white shadow">
        <div className="max-w-full mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <Link href="/" className="flex items-center text-2xl font-bold text-indigo-600">
              📚 Textbook Generation
            </Link>
            <div className="flex items-center space-x-4">
              <Link href="/" className="text-gray-700 hover:text-indigo-600">
                Home
              </Link>
              <Link href="/chapters" className="text-gray-700 hover:text-indigo-600">
                Chapters
              </Link>
              <Link href="/dashboard" className="text-gray-700 hover:text-indigo-600">
                Dashboard
              </Link>
              <UserMenu onLoginClick={() => setShowAuthModal(true)} />
            </div>
          </div>
        </div>
      </nav>

      <main className="flex-1 flex">
        <div className="flex-1 overflow-y-auto">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
            <div className="bg-white rounded-lg shadow-lg p-8">
          <div className="mb-6">
            <Link href="/chapters" className="text-indigo-600 hover:text-indigo-700">
              ← Back to Chapters
            </Link>
          </div>

          <h1 className="text-4xl font-bold text-gray-900 mb-2">{chapter.metadata.title}</h1>

          {chapter.metadata.difficulty && (
            <div className="mb-4">
              <span className="inline-block bg-indigo-100 text-indigo-800 text-sm px-3 py-1 rounded">
                {chapter.metadata.difficulty}
              </span>
              {chapter.metadata.estimated_read_time && (
                <span className="ml-3 text-gray-600 text-sm">
                  ⏱ {chapter.metadata.estimated_read_time}
                </span>
              )}
            </div>
          )}

          {chapter.metadata.learning_objectives && chapter.metadata.learning_objectives.length > 0 && (
            <div className="bg-blue-50 border border-blue-200 rounded p-4 mb-6">
              <h3 className="font-semibold text-blue-900 mb-2">Learning Objectives</h3>
              <ul className="list-disc list-inside text-blue-800 text-sm">
                {chapter.metadata.learning_objectives.map((obj, i) => (
                  <li key={i}>{obj}</li>
                ))}
              </ul>
            </div>
          )}

              <SelectableContent>
                <MarkdownRenderer content={chapter.content} />

                {chapter.metadata.keywords && chapter.metadata.keywords.length > 0 && (
                  <div className="mt-8 pt-6 border-t border-gray-200">
                    <h3 className="font-semibold text-gray-900 mb-3">Keywords</h3>
                    <div className="flex flex-wrap gap-2">
                      {chapter.metadata.keywords.map((keyword, i) => (
                        <span key={i} className="bg-gray-200 text-gray-800 text-xs px-3 py-1 rounded-full">
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </SelectableContent>
            </div>
          </div>
        </div>

        {/* Chat Sidebar */}
        <div className="hidden lg:block w-96 bg-white border-l border-gray-200 shadow-lg overflow-hidden">
          <ChatSidebar chapterId={chapterId} />
        </div>
      </main>

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSuccess={() => setShowAuthModal(false)}
      />
    </div>
  );
}
