import { sanitizeWishlist } from './lib/books';
import { isRecord } from './lib/guards';
import type { Theme, User, WishItem } from './types';

const KEY = 'booknest:state:v2';
const THEME_KEY = 'booknest:theme';
const USER_KEY = 'booknest:user';

export function loadWishlist(): WishItem[] {
  try {
    const raw = window.localStorage.getItem(KEY);
    if (raw === null) {
      return [];
    }
    const data: unknown = JSON.parse(raw);
    if (typeof data === 'object' && data !== null && 'wishlist' in data) {
      return sanitizeWishlist(data.wishlist);
    }
  } catch {
    // Повреждённый JSON или недоступный localStorage: начинаем с пустого списка.
  }
  return [];
}

export function saveWishlist(items: WishItem[]): void {
  try {
    window.localStorage.setItem(KEY, JSON.stringify({ wishlist: items }));
  } catch {
    // Хранилище переполнено или запрещено: приложение работает, просто без сохранения.
  }
}
export function loadTheme(): Theme | null {
  try {
    const raw = window.localStorage.getItem(THEME_KEY);
    return raw === 'light' || raw === 'dark' ? raw : null;
  } catch {
    return null; // localStorage недоступен: берём системную тему
  }
}

export function saveTheme(theme: Theme): void {
  try {
    window.localStorage.setItem(THEME_KEY, theme);
  } catch {
    // Не удалось сохранить: тема просто не запомнится.
  }
}

export function loadUser(): User | null {
  try {
    const raw = window.localStorage.getItem(USER_KEY);
    if (raw === null) {
      return null;
    }
    const data: unknown = JSON.parse(raw);
    if (isRecord(data) && typeof data.name === 'string' && data.name !== '') {
      return { name: data.name };
    }
  } catch {
    // Повреждённые данные: считаем, что пользователь не вошёл.
  }
  return null;
}

export function saveUser(user: User | null): void {
  try {
    if (user === null) {
      window.localStorage.removeItem(USER_KEY);
    } else {
      window.localStorage.setItem(USER_KEY, JSON.stringify(user));
    }
  } catch {
    // Не удалось сохранить: вход не запомнится.
  }
}
