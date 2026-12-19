import { NavLink, Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useTheme } from '../hooks/useTheme';
import { Button } from './Button';

interface AppHeaderProps { wishlistCount: number; }
export function AppHeader({ wishlistCount }: AppHeaderProps) {
  const { theme, toggleTheme } = useTheme();
  const { user, login, logout } = useAuth();
  return <header className="site-header">
    <Link className="site-header__logo" to="/books">BookNest</Link>
    <nav className="site-nav" aria-label="Основная навигация"><ul>
      <li><NavLink to="/books">Каталог</NavLink></li>
      <li><NavLink to="/books/new">Выдача книги</NavLink></li>
      <li><NavLink to="/wishlist">Мой список ({wishlistCount})</NavLink></li>
      <li><NavLink to="/loans">Мои выдачи</NavLink></li>
      <li><Button pressed={theme === 'dark'} onClick={toggleTheme}>Тёмная тема</Button></li>
      <li>{user === null ? <Button onClick={() => login('Читатель')}>Войти</Button> : <Button onClick={logout}>Выйти ({user.name})</Button>}</li>
    </ul></nav>
  </header>;
}
