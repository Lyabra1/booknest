import { Navigate, Route, Routes } from 'react-router-dom';
import { RootLayout } from './app/RootLayout';
import { RequireAuth } from './app/RequireAuth';
import { BookDetailsPage } from './pages/BookDetailsPage';
import { CatalogPage } from './pages/CatalogPage';
import { LoginPage } from './pages/LoginPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { LoanFormPage } from './pages/LoanFormPage';
import { LoansPage } from './pages/LoansPage';
import { WishlistPage } from './pages/WishlistPage';

export function App() {
  return <Routes>
    <Route element={<RootLayout />}>
      <Route index element={<Navigate to="/books" replace />} />
      <Route path="books" element={<CatalogPage />} />
      <Route path="books/:bookId" element={<BookDetailsPage />} />
      <Route path="login" element={<LoginPage />} />
      <Route element={<RequireAuth />}>
        <Route path="loans" element={<LoansPage />} />
        <Route path="wishlist" element={<WishlistPage />} />
        <Route path="books/new" element={<LoanFormPage />} />
        <Route path="books/:bookId/edit" element={<LoanFormPage />} />
      </Route>
      <Route path="*" element={<NotFoundPage />} />
    </Route>
  </Routes>;
}
