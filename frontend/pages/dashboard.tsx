import React from 'react';
import Link from 'next/link';

export default function Dashboard() {
  const recentActivity = [
    { id: 1, action: 'Viewed Chapter 1: Introduction to Robot Kinematics', time: '2 hours ago' },
    { id: 2, action: 'Completed Quiz on Kinematics', time: '5 hours ago' },
    { id: 3, action: 'Started Chapter 2: Motion Planning', time: '1 day ago' },
    { id: 4, action: 'Switched to Urdu language', time: '2 days ago' },
  ];

  const stats = [
    { label: 'Chapters Read', value: '3', icon: '📖' },
    { label: 'Quizzes Completed', value: '2', icon: '✅' },
    { label: 'Learning Streak', value: '7 days', icon: '🔥' },
    { label: 'Points Earned', value: '245', icon: '⭐' },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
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
              <Link href="/dashboard" className="text-indigo-600 font-semibold">
                Dashboard
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <h2 className="text-3xl font-bold text-gray-900 mb-8">Your Learning Dashboard</h2>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {stats.map((stat, i) => (
            <div key={i} className="bg-white rounded-lg shadow p-6 text-center">
              <div className="text-4xl mb-3">{stat.icon}</div>
              <div className="text-3xl font-bold text-indigo-600 mb-2">{stat.value}</div>
              <div className="text-gray-600">{stat.label}</div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Learning Progress */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">Learning Progress</h3>
              <div className="space-y-4">
                {[
                  { chapter: 'Chapter 1', progress: 100 },
                  { chapter: 'Chapter 2', progress: 65 },
                  { chapter: 'Chapter 3', progress: 30 },
                  { chapter: 'Chapter 4', progress: 0 },
                  { chapter: 'Chapter 5', progress: 0 },
                ].map((item, i) => (
                  <div key={i}>
                    <div className="flex justify-between mb-2">
                      <span className="text-gray-700 font-medium">{item.chapter}</span>
                      <span className="text-gray-600">{item.progress}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-indigo-600 h-2 rounded-full"
                        style={{ width: `${item.progress}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Recommended Content */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">Recommended for You</h3>
              <div className="space-y-3">
                <Link
                  href="/chapters/2"
                  className="block p-4 border border-gray-200 rounded hover:border-indigo-600 hover:bg-indigo-50 transition"
                >
                  <h4 className="font-semibold text-indigo-600">Continue: Motion Planning</h4>
                  <p className="text-gray-600 text-sm">You're 65% through this chapter</p>
                </Link>
                <Link
                  href="/chapters/3"
                  className="block p-4 border border-gray-200 rounded hover:border-indigo-600 hover:bg-indigo-50 transition"
                >
                  <h4 className="font-semibold text-indigo-600">Next Up: Sensor Technology</h4>
                  <p className="text-gray-600 text-sm">Based on your interests</p>
                </Link>
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Recent Activity */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
              <div className="space-y-3">
                {recentActivity.map((item) => (
                  <div key={item.id} className="border-b pb-3 last:border-b-0">
                    <p className="text-sm text-gray-700">{item.action}</p>
                    <p className="text-xs text-gray-500">{item.time}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Actions */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
              <div className="space-y-3">
                <button className="w-full bg-indigo-600 text-white py-2 rounded hover:bg-indigo-700 transition text-sm">
                  Start New Quiz
                </button>
                <button className="w-full bg-white border border-indigo-600 text-indigo-600 py-2 rounded hover:bg-indigo-50 transition text-sm">
                  Switch to Urdu
                </button>
              </div>
            </div>

            {/* Profile */}
            <div className="bg-indigo-50 rounded-lg p-6">
              <div className="text-center">
                <div className="text-4xl mb-3">👤</div>
                <h4 className="font-semibold text-gray-900 mb-2">Student User</h4>
                <p className="text-sm text-gray-600 mb-3">
                  Learning English | Level: Intermediate
                </p>
                <button className="text-indigo-600 text-sm font-semibold hover:text-indigo-700">
                  Edit Profile
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
