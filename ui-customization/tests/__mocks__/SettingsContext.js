import React from 'react';

const SettingsContext = React.createContext({});

export const useSettingsContext = () => React.useContext(SettingsContext);
export default SettingsContext;
