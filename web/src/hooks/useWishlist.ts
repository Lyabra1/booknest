import { useContext } from 'react';
import { WishlistContext } from '../context/WishlistContext';

export function useWishlist() {
  const value = useContext(WishlistContext);
  if (value === null) throw new Error('useWishlist должен использоваться внутри WishlistProvider');
  return value;
}
