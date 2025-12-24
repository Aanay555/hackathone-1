// @ts-check
// Note: type annotations allow type checking and IDEs autocompletion

const {themes} = require('prism-react-renderer');

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'AI-Powered Robotics Textbook',
  tagline: 'Generate, personalize, and translate educational content with advanced AI',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://your-docusaurus-site.example.com',
  // Set the /<baseUrl>/ pathname under which your site is served
  baseUrl: '/',

  // GitHub pages deployment config.
  organizationName: 'your-org', // Your GitHub org/user name.
  projectName: 'robotics-textbook', // Your repo name.

  onBrokenLinks: 'warn',
  onBrokenMarkdownLinks: 'warn',

  // i18n for Urdu support
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ur'],
    localeConfigs: {
      en: {
        label: 'English',
        direction: 'ltr',
      },
      ur: {
        label: 'اردو',
        direction: 'rtl',
      },
    },
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          routeBasePath: 'chapters', // Changed from 'docs' to 'chapters'
        },
        blog: false, // Disable blog if not needed
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/docusaurus-social-card.jpg',
      navbar: {
        title: 'Textbook Generation',
        logo: {
          alt: 'Textbook Logo',
          src: 'img/logo.svg',
        },
        items: [
          {
            to: '/chapters/intro',
            label: 'Chapters',
            position: 'left',
          },
          {
            type: 'localeDropdown',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Chapters',
            items: [
              {
                label: 'Introduction to Robot Kinematics',
                to: '/chapters/01-introduction-to-robot-kinematics',
              },
              {
                label: 'Motion Planning',
                to: '/chapters/02-motion-planning-and-collision-avoidance',
              },
              {
                label: 'Sensor Technology',
                to: '/chapters/03-sensor-technology-and-fusion',
              },
              {
                label: 'Control Systems',
                to: '/chapters/04-control-systems-for-robotic-manipulators',
              },
              {
                label: 'AI in Robotics',
                to: '/chapters/05-artificial-intelligence-in-robotics',
              },
            ],
          },
          {
            title: 'Features',
            items: [
              {
                label: 'LLM Generation',
                href: '#',
              },
              {
                label: 'RAG Integration',
                href: '#',
              },
              {
                label: 'Multilingual Support',
                href: '#',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Robotics Textbook Project.`,
      },
      prism: {
        theme: themes.github,
        darkTheme: themes.dracula,
      },
    }),
};

module.exports = config;
