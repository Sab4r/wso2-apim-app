// MUI theme carrying the "custom" section the WSO2 portals expect (subset of defaultTheme.js).
import { createTheme } from '@mui/material/styles';

export const publisherTheme = (footer = {}) => createTheme({
    custom: {
        wrapperBackground: '#f5f5f5',
        footer: {
            background: 'rgb(0, 51, 102)', color: 'rgb(255, 255, 255)', height: 50, text: '', ...footer,
        },
    },
});

export const devportalTheme = (custom = {}) => {
    const base = createTheme({ palette: { background: { drawer: '#1a1f2f' } } });
    return createTheme(base, {
        custom: {
            backgroundImage: '',
            page: {
                style: 'fluid', width: 1240, border: 'none', emptyAreadBackground: '#ffffff',
            },
            banner: {
                active: false, style: 'text', text: '', image: '', ...custom.banner,
            },
            appBar: {
                logo: '/site/public/images/logo.svg',
                logoHeight: 34,
                logoWidth: 222,
                background: '#1d2d3e',
                activeBackground: '#2c3e50',
                backgroundImage: '',
                showSearch: false,
                drawerWidth: 200,
                ...custom.appBar,
            },
            footer: {
                active: true,
                text: '',
                footerHTML: '',
                dangerMode: false,
                background: '#003366',
                color: '#ffffff',
                height: 50,
                ...custom.footer,
            },
            languageSwitch: { active: false },
            publicTenantStore: { active: false },
        },
    });
};
