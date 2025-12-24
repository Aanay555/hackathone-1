import React, { useState } from 'react';
import Link from 'next/link';
import { useTranslation } from 'next-i18next';
import { serverSideTranslations } from 'next-i18next/serverSideTranslations';
import { GetStaticProps } from 'next';
import { UserMenu } from '@/components/UserMenu';
import { AuthModal } from '@/components/auth/AuthModal';

export default function Home() {
  const { t } = useTranslation(['common', 'chapters']);
  const [showAuthModal, setShowAuthModal] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-indigo-600">📚 Textbook Generation</h1>
            </div>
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

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onSuccess={() => setShowAuthModal(false)}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <section className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            {t('common.title')}
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            {t('common.description')}
          </p>
          <div className="flex justify-center gap-4">
            <Link
              href="/chapters"
              className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition"
            >
              View Chapters
            </Link>
            <Link
              href="/dashboard"
              className="bg-white text-indigo-600 px-6 py-3 rounded-lg border border-indigo-600 hover:bg-gray-50 transition"
            >
              Dashboard
            </Link>
          </div>
        </section>

        <section className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-4">🤖</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">LLM Generation</h3>
            <p className="text-gray-600">
              Generate chapters with Claude API using deterministic output (temperature=0)
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-4">🔍</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">RAG Integration</h3>
            <p className="text-gray-600">
              Semantic search with Qdrant vector database for accurate citations
            </p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-4">🌍</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Multilingual</h3>
            <p className="text-gray-600">
              Urdu translation with RTL support and format preservation
            </p>
          </div>
        </section>

        <section className="bg-white rounded-lg shadow p-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-4">Sample Chapters</h3>
          <div className="space-y-3">
            <Link
              href="/chapters/1"
              className="block p-4 border border-gray-200 rounded hover:border-indigo-600 hover:bg-indigo-50 transition"
            >
              <h4 className="font-semibold text-indigo-600">Chapter 1: {t('chapters.introduction')}</h4>
              <p className="text-gray-600 text-sm">{t('chapters.introDescription')}</p>
            </Link>
            <Link
              href="/chapters/2"
              className="block p-4 border border-gray-200 rounded hover:border-indigo-600 hover:bg-indigo-50 transition"
            >
              <h4 className="font-semibold text-indigo-600">Chapter 2: {t('chapters.motionPlanning')}</h4>
              <p className="text-gray-600 text-sm">{t('chapters.motionDescription')}</p>
            </Link>
            <Link
              href="/chapters/3"
              className="block p-4 border border-gray-200 rounded hover:border-indigo-600 hover:bg-indigo-50 transition"
            >
              <h4 className="font-semibold text-indigo-600">Chapter 3: {t('chapters.sensors')}</h4>
              <p className="text-gray-600 text-sm">{t('chapters.sensorsDescription')}</p>
            </Link>
          </div>
        </section>
      </main>

      <footer className="bg-gray-800 text-white mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <p className="text-center">© 2025 Textbook Generation System. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}

export const getStaticProps: GetStaticProps = async ({ locale }) => {
  return {
    props: {
      ...(await serverSideTranslations(locale || 'en', ['common', 'chapters'])),
    },
  };
};
