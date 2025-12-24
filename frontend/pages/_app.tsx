import type { AppProps } from 'next/app';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/router';
import { appWithTranslation } from 'next-i18next';
import { useAuthStore } from '@/store/authStore';

// Import Global CSS
import '../styles/globals.css';

function App({ Component, pageProps }: AppProps) {
  const [isInitialized, setIsInitialized] = useState(false);
  const checkAuth = useAuthStore((state) => state.checkAuth);
  const router = useRouter();

  // Initialize auth on app load
  useEffect(() => {
    const initAuth = async () => {
      try {
        // Always check auth on app load to validate stored tokens
        // This handles cases where tokens may have expired
        await checkAuth();
      } catch (error) {
        console.warn('Auth verification failed:', error);
        // Continue initialization even if auth check fails
        // User can log in manually
      } finally {
        setIsInitialized(true);
      }
    };

    initAuth();
  }, [checkAuth]);

  // Handle RTL direction for Urdu
  useEffect(() => {
    const htmlElement = document.documentElement;
    const currentLocale = router.locale || 'en';
    const rtlLocales = ['ur', 'ar', 'he', 'fa', 'ps'];

    if (rtlLocales.includes(currentLocale)) {
      htmlElement.setAttribute('dir', 'rtl');
      htmlElement.setAttribute('lang', currentLocale);
    } else {
      htmlElement.setAttribute('dir', 'ltr');
      htmlElement.setAttribute('lang', currentLocale);
    }
  }, [router.locale]);

  // Show loading while initializing
  if (!isInitialized) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-50">
        <div className="animate-spin">
          <div className="w-8 h-8 border-4 border-indigo-200 border-t-indigo-600 rounded-full" />
        </div>
      </div>
    );
  }

  return (
    <div className="antialiased">
      <Component {...pageProps} />
    </div>
  );
}

export default appWithTranslation(App);
