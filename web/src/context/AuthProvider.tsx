import { useCallback, useMemo, useState, type ReactNode } from 'react';
import { loadUser, saveUser } from '../storage';
import type { User } from '../types';
import { AuthContext } from './AuthContext';

interface AuthProviderProps {
  children: ReactNode;
}

// Заглушка текущего пользователя: проверки пароля нет, имя просто запоминается.
export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(loadUser);

  const login = useCallback((name: string) => {
    const next: User = { name };
    setUser(next);
    saveUser(next);
  }, []);

  const logout = useCallback(() => {
    setUser(null);
    saveUser(null);
  }, []);

  const value = useMemo(() => ({ user, login, logout }), [user, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
