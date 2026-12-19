import { useNavigate, useParams } from 'react-router-dom';
import { BookPage } from '../components/BookPage';
import { useWishlist } from '../hooks/useWishlist';
import { isWished } from '../lib/books';

export function BookDetailsPage() {
  const { bookId = '' } = useParams();
  const navigate = useNavigate();
  const wishlist = useWishlist();
  return <main className="page page--narrow"><BookPage id={bookId} inWishlist={isWished(wishlist.items, bookId)} onBack={() => navigate('/books')} onToggleWish={wishlist.toggle} /></main>;
}
