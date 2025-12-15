import React from 'react';
import ReactDOM from 'react-dom/client';
import './i18n';
import AntdLocaleProvider from './components/providers/AntdLocaleProvider';
import App from './App';
import './styles/global.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <AntdLocaleProvider>
      <App />
    </AntdLocaleProvider>
  </React.StrictMode>
);
