import { useCallback } from 'react';
import { getBook } from '../api/books';
import type { BookState } from '../types';
import { useFetch } from './useFetch';

// Загрузка одной книги по идентификатору.
export function useBook(id: string): BookState & { retry: () => void } {
  const fetcher = useCallback((signal: AbortSignal) => getBook(id, signal), [id]);
  const { data, loading, error, retry } = useFetch(fetcher);
  return { book: data, loading, error, retry };
}
