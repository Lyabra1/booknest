import { useAuth } from '../hooks/useAuth';
import { useTheme } from '../hooks/useTheme';
import { Button } from './Button';

interface AppHeaderProps {
  wishlistCount: number;
}

export function AppHeader({ wishlistCount }: AppHeaderProps) {
  const { theme, toggleTheme } = useTheme();
  const { user, login, logout } = useAuth();

  return (
    <header className="site-header">
      <a className="site-header__logo" href="/">
        BookNest
      </a>
      <nav className="site-nav" aria-label="Основная навигация">
        <ul>
          <li>
            <a href="/" aria-current="page">
              Каталог
            </a>
          </li>
          {/* loan.html и profile.html остались в старом проекте: в React-версии они пока не открываются */}
          <li>
            <a href="loan.html">Выдача книги</a>
          </li>
          <li>
            <a href="profile.html">Профиль</a>
          </li>
          <li>
            <a href="#wishlist-title">Мой список ({wishlistCount})</a>
          </li>
          <li>
            <Button pressed={theme === 'dark'} onClick={toggleTheme}>
              Тёмная тема
            </Button>
          </li>
          <li>
            {user === null ? (
              <Button onClick={() => login('Читатель')}>Войти</Button>
            ) : (
              <Button onClick={logout}>Выйти ({user.name})</Button>
            )}
          </li>
        </ul>
      </nav>
    </header>
  );
}