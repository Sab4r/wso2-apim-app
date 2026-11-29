import React from 'react';
import { render, screen } from '@testing-library/react';
import { ThemeProvider } from '@mui/material/styles';
import { IntlProvider } from 'react-intl';
import Configurations from 'Config';
import Footer from 'AppComponents/Base/Footer/Footer';
import { publisherTheme } from '../theme';

const renderFooter = (theme) => render(
    <IntlProvider locale='en'>
        <ThemeProvider theme={theme}>
            <Footer />
        </ThemeProvider>
    </IntlProvider>,
);

describe('Publisher Footer (override)', () => {
    afterEach(() => {
        Configurations.app.feedback.enable = false;
    });

    test('shows the custom product version and branding by default', () => {
        renderFooter(publisherTheme());
        // DEMO (CDC §1.d): deliberately broken assertion to prove that a failing test blocks the pipeline
        expect(screen.getByText(/WSO2 API-M 9\.9\.9/)).toBeInTheDocument();
        expect(screen.getByText(/Custom Branding/)).toBeInTheDocument();
    });

    test('applies the footer colours of the theme', () => {
        const { container } = renderFooter(publisherTheme({ background: 'rgb(10, 20, 30)', color: 'rgb(1, 2, 3)' }));
        const footer = container.querySelector('footer');
        expect(footer).toHaveClass('Footer-footer');
        expect(footer).toHaveStyle({ background: 'rgb(10, 20, 30)', color: 'rgb(1, 2, 3)' });
    });

    test('a theme footer text replaces the default message', () => {
        renderFooter(publisherTheme({ text: 'Inetum Tunisie API Platform' }));
        expect(screen.getByText('Inetum Tunisie API Platform')).toBeInTheDocument();
        expect(screen.queryByText(/WSO2 API-M/)).not.toBeInTheDocument();
    });

    test('FeedbackForm is hidden when feedback is disabled', () => {
        renderFooter(publisherTheme());
        expect(screen.queryByTestId('feedback-form')).not.toBeInTheDocument();
    });

    test('FeedbackForm is rendered when feedback is enabled in the configuration', () => {
        Configurations.app.feedback.enable = true;
        renderFooter(publisherTheme());
        expect(screen.getByTestId('feedback-form')).toBeInTheDocument();
    });
});
