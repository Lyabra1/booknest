import { createContext } from 'react';
import type { WishItem } from '../types';

export interface WishlistContextValue {
  items: WishItem[];
  toggle: (book: WishItem) => void;
}
export const WishlistContext = createContext<WishlistContextValue | null>(null);
