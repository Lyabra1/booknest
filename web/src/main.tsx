import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import './styles/tokens.css';
import './styles/base.css';
import './styles/layout.css';
import './styles/components.css';
import './styles/react.css';
import { App } from './App';
import { AuthProvider } from './context/AuthProvider';
import { ThemeProvider } from './context/ThemeProvider';
import { WishlistProvider } from './context/WishlistProvider';

createRoot(document.getElementById('root')!).render(
  <StrictMode><ThemeProvider><AuthProvider><WishlistProvider><BrowserRouter><App /></BrowserRouter></WishlistProvider></AuthProvider></ThemeProvider></StrictMode>,
);
