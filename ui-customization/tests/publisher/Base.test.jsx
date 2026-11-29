import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { ThemeProvider } from '@mui/material/styles';
import { IntlProvider } from 'react-intl';
import userThemes from 'userCustomThemes';
import Base from '../../publisher/override/src/app/components/Base';
import { publisherTheme } from '../theme';

const renderBase = () => render(
    <IntlProvider locale='en'>
        <ThemeProvider theme={publisherTheme()}>
            <Base user={{ name: 'admin' }}>
                <p>page content</p>
            </Base>
        </ThemeProvider>
    </IntlProvider>,
);

describe('Publisher Base layout (override)', () => {
    afterEach(() => {
        delete userThemes.custom;
    });

    test('page title comes from the default theme when no user theme exists', async () => {
        renderBase();
        await waitFor(() => expect(document.title).toBe('[Default] Publisher'));
    });

    test('page title comes from the user custom theme when it defines one', async () => {
        userThemes.custom = { title: { prefix: 'Inetum | ', suffix: 'API Publisher' } };
        renderBase();
        await waitFor(() => expect(document.title).toBe('Inetum | API Publisher'));
    });

    test('renders header (with the user), children and the custom footer', () => {
        renderBase();
        expect(screen.getByTestId('header')).toHaveTextContent('admin');
        expect(screen.getByText('page content')).toBeInTheDocument();
        expect(screen.getByText(/Custom Branding/)).toBeInTheDocument();
    });
});
