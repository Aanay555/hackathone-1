const path = require('path');

module.exports = {
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ur'],
  },
  ns: ['common', 'chapters', 'dashboard', 'auth'],
  defaultNS: 'common',
  localeDetection: true,
  localePath: path.resolve('./public/locales'),
  backend: {
    loadPath: './public/locales/{{lng}}/{{ns}}.json',
  },
};
