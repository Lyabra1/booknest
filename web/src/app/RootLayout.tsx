import { Outlet } from 'react-router-dom';
import { AppFooter } from '../components/AppFooter';
import { AppHeader } from '../components/AppHeader';
import { useWishlist } from '../hooks/useWishlist';

export function RootLayout() {
  const wishlist = useWishlist();
  return <><AppHeader wishlistCount={wishlist.items.length} /><Outlet /><AppFooter /></>;
}
