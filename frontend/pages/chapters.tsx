import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useTranslation } from 'next-i18next';
import { serverSideTranslations } from 'next-i18next/serverSideTranslations';
import { GetStaticProps } from 'next';
import { UserMenu } from '@/components/UserMenu';
import { AuthModal } from '@/components/auth/AuthModal';
import { apiService } from '@/lib/api';

interface Chapter {
  id: string;
  title: string;
  difficulty?: string;
  estimated_read_time?: string;
}

export default function ChaptersPage() {
  const { t } = useTranslation(['chapters', 'common']);
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);

  useEffect(() => {
    const fetchChapters = async () => {
      try {
        setLoading(true);
        const response = await apiService.chapters.listChapters();
        setChapters(response.data.chapters || []);
        setError(null);
      } catch (err) {
        console.error('Failed to fetch chapters:', err);
        setError('Failed to load chapters. Make sure the backend is running at http://localhost:8000');
        setChapters([]);
      } finally {
        setLoading(false);
      }
    };

    fetchChapters();
  }, []);

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <Link href="/" className="text-2xl font-bold text-indigo-600">
                📚 Textbook Generation
              </Link>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/" className="text-gray-700 hover:text-indigo-600">
                Home
              </Link>
              <Link href="/chapters" className="text-indigo-600 font-semibold">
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

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSuccess={() => setShowAuthModal(false)}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <h2 className="text-3xl font-bold text-gray-900 mb-8">{t('chapters.available')}</h2>

        {loading && (
          <div className="text-center py-12">
            <p className="text-gray-600 text-lg">{t('chapters.loading')}</p>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {!loading && chapters.length === 0 && !error && (
          <div className="text-center py-12">
            <p className="text-gray-600 text-lg">{t('chapters.noChapters')}</p>
          </div>
        )}

        {!loading && chapters.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {chapters.map((chapter) => (
              <Link
                key={chapter.id}
                href={`/chapters/${chapter.id}`}
                className="bg-white rounded-lg shadow hover:shadow-lg transition p-6"
              >
                <div className="flex items-start justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900 flex-1">
                    {chapter.title}
                  </h3>
                  <span className="text-2xl ml-2">📖</span>
                </div>
                {chapter.difficulty && (
                  <div className="mb-2">
                    <span className="inline-block bg-indigo-100 text-indigo-800 text-xs px-2 py-1 rounded">
                      {t('chapters.difficulty')}: {chapter.difficulty}
                    </span>
                  </div>
                )}
                {chapter.estimated_read_time && (
                  <p className="text-gray-500 text-sm mb-4">
                    ⏱ {t('chapters.readTime')}: {chapter.estimated_read_time}
                  </p>
                )}
                <div className="text-indigo-600 font-semibold hover:text-indigo-700">
                  {t('chapters.readChapter')} →
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export const getStaticProps: GetStaticProps = async ({ locale }) => {
  return {
    props: {
      ...(await serverSideTranslations(locale || 'en', ['chapters', 'common'])),
    },
  };
};
