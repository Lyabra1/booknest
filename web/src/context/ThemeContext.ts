import { createContext } from 'react';
import type { Theme } from '../types';

export interface ThemeContextValue {
  theme: Theme;
  toggleTheme: () => void;
}

// null означает «нет провайдера»: useTheme в этом случае бросает понятную ошибку.
export const ThemeContext = createContext<ThemeContextValue | null>(null);
