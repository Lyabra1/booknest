import { useNavigate } from 'react-router-dom';
import { FiltersPanel } from '../components/FiltersPanel';
import { SearchResults } from '../components/SearchResults';
import { useBooks } from '../hooks/useBooks';
import { useSearchRequest } from '../hooks/useSearchRequest';
import { useWishlist } from '../hooks/useWishlist';

export function CatalogPage() {
  const navigate = useNavigate();
  const filters = useSearchRequest();
  const search = useBooks(filters.request);
  const wishlist = useWishlist();
  return <main className="page page--catalog">
    <h1>Каталог книг</h1>
    <FiltersPanel text={filters.text} sort={filters.request.sort} onTextChange={filters.changeText} onSortChange={filters.changeSort} onSubmit={filters.submit} onReset={filters.reset} />
    <SearchResults state={search} query={filters.request.query} page={filters.request.page} wishlist={wishlist.items} onToggleWish={wishlist.toggle} onOpen={(id) => navigate(`/books/${encodeURIComponent(id)}`)} onPageChange={filters.changePage} onRetry={search.retry} />
  </main>;
}
