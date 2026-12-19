import { useCallback, useEffect, useState, type ReactNode } from 'react';
import { toggleWish } from '../lib/books';
import { loadWishlist, saveWishlist } from '../storage';
import type { WishItem } from '../types';
import { WishlistContext } from './WishlistContext';

export function WishlistProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<WishItem[]>(loadWishlist);
  useEffect(() => { saveWishlist(items); }, [items]);
  const toggle = useCallback((book: WishItem) => setItems((previous) => toggleWish(previous, book)), []);
  return <WishlistContext.Provider value={{ items, toggle }}>{children}</WishlistContext.Provider>;
}
