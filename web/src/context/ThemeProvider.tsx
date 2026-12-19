import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { loadTheme, saveTheme } from '../storage';
import type { Theme } from '../types';
import { ThemeContext } from './ThemeContext';

interface ThemeProviderProps {
  children: ReactNode;
}

// Без сохранённого выбора берём системную тему.
function systemTheme(): Theme {
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

export function ThemeProvider({ children }: ThemeProviderProps) {
  const [theme, setTheme] = useState<Theme>(() => loadTheme() ?? systemTheme());

  // Синхронизация с внешним миром: атрибут на <html>, по нему CSS выбирает набор цветов.
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const toggleTheme = useCallback(() => {
    const next: Theme = theme === 'dark' ? 'light' : 'dark';
    setTheme(next);
    saveTheme(next); // запоминаем только осознанный выбор пользователя
  }, [theme]);

  const value = useMemo(() => ({ theme, toggleTheme }), [theme, toggleTheme]);
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}
