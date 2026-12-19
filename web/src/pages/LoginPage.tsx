import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { Button } from '../components/Button';

export function LoginPage() {
  const { user, login } = useAuth();
  const location = useLocation();
  const from = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname ?? '/loans';
  if (user) return <Navigate to={from} replace />;
  return <main className="page page--narrow"><h1>Вход</h1><p>В лабораторной используется заглушка авторизации.</p><Button onClick={() => login('Читатель')}>Войти как читатель</Button></main>;
}
