import { WishlistPanel } from '../components/WishlistPanel';
import { useWishlist } from '../hooks/useWishlist';

export function WishlistPage() {
  const wishlist = useWishlist();
  return <main className="page page--narrow"><h1>Мой список</h1><WishlistPanel items={wishlist.items} onToggle={wishlist.toggle} /></main>;
}
