// Unit tests of the React overrides (E04). WSO2 internal modules (webpack aliases AppComponents/*,
// AppData/*, Config, Settings, userCustomThemes...) are replaced by small mocks in tests/__mocks__.
const m = (file) => `<rootDir>/tests/__mocks__/${file}`;

const common = {
    testEnvironment: 'jsdom',
    setupFilesAfterEnv: ['<rootDir>/tests/setup.js'],
    transform: { '^.+\.[jt]sx?$': 'babel-jest' },
};

module.exports = {
    collectCoverageFrom: [
        'publisher/override/src/**/*.{js,jsx}',
        'devportal/override/src/**/*.{js,jsx}',
    ],
    coverageDirectory: '<rootDir>/../coverage',
    coverageReporters: ['lcov', 'text-summary', 'cobertura'],
    coverageThreshold: { global: { lines: 60 } },
    projects: [
        {
            ...common,
            displayName: 'publisher',
            testMatch: ['<rootDir>/tests/publisher/**/*.test.jsx'],
            moduleNameMapper: {
                '^AppComponents/Base/Footer/Footer$':
                    '<rootDir>/publisher/override/src/app/components/Base/Footer/Footer.jsx',
                '^AppComponents/Base/Header$': m('Header.jsx'),
                '^\./FeedbackForm$': m('FeedbackForm.jsx'),
                '^Config$': m('publisherConfig.js'),
                '^AppData/defaultTheme$': m('defaultTheme.js'),
                '^userCustomThemes$': m('userCustomThemes.js'),
            },
        },
        {
            ...common,
            displayName: 'devportal',
            testMatch: ['<rootDir>/tests/devportal/**/*.test.jsx'],
            moduleNameMapper: {
                '^AppComponents/Base/Header/Search/HeaderSearch$': m('Stub.jsx'),
                '^AppComponents/Shared/SettingsContext$': m('SettingsContext.js'),
                '^AppComponents/Shared/HTMLRender$': m('HTMLRender.jsx'),
                '^Settings$': m('devportalSettings.js'),
                '^AppData/api$': m('api.js'),
                '^\.\./\.\./data/AuthManager$': m('AuthManager.js'),
                '^\./Header/(LanuageSelector|GlobalNavbar)$': m('Stub.jsx'),
                '^\.\./Shared/VerticalDivider$': m('Stub.jsx'),
            },
        },
    ],
};
