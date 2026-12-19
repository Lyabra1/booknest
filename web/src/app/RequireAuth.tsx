import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export function RequireAuth() {
  const { user } = useAuth();
  const location = useLocation();
  if (user === null) return <Navigate to="/login" replace state={{ from: location }} />;
  return <Outlet />;
}
