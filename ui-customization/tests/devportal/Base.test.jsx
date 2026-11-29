import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { ThemeProvider } from '@mui/material/styles';
import { IntlProvider } from 'react-intl';
import { MemoryRouter } from 'react-router-dom';
import SettingsContext from 'AppComponents/Shared/SettingsContext';
import AuthManager from '../__mocks__/AuthManager';
import Layout from '../../devportal/override/src/app/components/Base';
import { devportalTheme } from '../theme';

const defaultSettings = {
    tenantDomain: null,
    setTenantDomain: jest.fn(),
    settings: { IsPasswordChangeEnabled: true },
};

const renderLayout = ({ theme = devportalTheme(), settings = defaultSettings } = {}) => render(
    <IntlProvider locale='en'>
        <MemoryRouter initialEntries={['/apis']}>
            <SettingsContext.Provider value={settings}>
                <ThemeProvider theme={theme}>
                    <Layout>
                        <p>devportal content</p>
                    </Layout>
                </ThemeProvider>
            </SettingsContext.Provider>
        </MemoryRouter>
    </IntlProvider>,
);

describe('DevPortal Base layout (override)', () => {
    beforeEach(() => {
        AuthManager.getUser.mockReturnValue(null);
        sessionStorage.clear();
    });

    test('shows the branded footer when no footer HTML is configured', () => {
        renderLayout();
        expect(screen.getByText(/WSO2 4\.7\.0\+0\.5\.0-SNAPSHOT \| Custom Branding/)).toBeInTheDocument();
        expect(screen.getByText('devportal content')).toBeInTheDocument();
    });

    test('footer HTML from the theme goes through HTMLRender (sanitised path)', () => {
        renderLayout({ theme: devportalTheme({ footer: { footerHTML: '<b>Inetum</b>' } }) });
        expect(screen.getByTestId('html-render')).toHaveTextContent('<b>Inetum</b>');
        expect(screen.queryByText(/Custom Branding/)).not.toBeInTheDocument();
    });

    test('no footer at all when the theme disables it', () => {
        const { container } = renderLayout({ theme: devportalTheme({ footer: { active: false } }) });
        expect(container.querySelector('footer')).toBeNull();
    });

    test('logged-in user: menu shows the name without @carbon.super, Change Password and Logout', () => {
        AuthManager.getUser.mockReturnValue({ name: 'alice@carbon.super' });
        renderLayout();
        const toggle = screen.getByRole('button', { name: /user menu/i });
        expect(toggle).toHaveTextContent('alice');
        expect(toggle).not.toHaveTextContent('@carbon.super');
        fireEvent.click(toggle);
        expect(screen.getByText('Logout')).toBeInTheDocument();
        expect(screen.getByText('Change Password')).toBeInTheDocument();
    });

    test('error case: null user does not crash and offers Sign-in', () => {
        renderLayout();
        expect(screen.getByText(/Sign-in/)).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /user menu/i })).not.toBeInTheDocument();
    });

    test('error case: missing settings do not crash when the user menu opens', () => {
        AuthManager.getUser.mockReturnValue({ name: 'bob' });
        renderLayout({ settings: { tenantDomain: null, setTenantDomain: jest.fn() } });
        fireEvent.click(screen.getByRole('button', { name: /user menu/i }));
        expect(screen.getByText('Logout')).toBeInTheDocument();
        expect(screen.queryByText('Change Password')).not.toBeInTheDocument();
    });
});
