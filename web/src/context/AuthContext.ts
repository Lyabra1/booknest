import { createContext } from 'react';
import type { User } from '../types';

export interface AuthContextValue {
  user: User | null; // null = гость
  login: (name: string) => void; // заглушка: настоящая авторизация появится в ЛР 9
  logout: () => void;
}

export const AuthContext = createContext<AuthContextValue | null>(null);
