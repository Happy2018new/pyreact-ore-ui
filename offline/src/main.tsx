import React from 'react';
import ReactDOM from 'react-dom/client';
import './generated/keyframes_and_gradients.css';
import { App } from './workbench/App';

const rootEl = document.getElementById('root');
if (!rootEl) {
  throw new Error('Missing #root element in offline/index.html');
}

ReactDOM.createRoot(rootEl).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
