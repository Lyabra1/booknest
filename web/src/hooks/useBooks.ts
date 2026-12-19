import { useCallback } from 'react';
import { searchBooks } from '../api/books';
import { MIN_QUERY_LENGTH } from '../lib/books';
import type { SearchRequest, SearchState } from '../types';
import { useFetch } from './useFetch';

// Поиск книг: превращает параметры запроса в загрузку через useFetch.
export function useBooks(request: SearchRequest): SearchState & { retry: () => void } {
  const { query, page, sort } = request;
  const isActive = query.length >= MIN_QUERY_LENGTH; // слишком короткий запрос не отправляем

  const fetcher = useCallback(
    (signal: AbortSignal) => searchBooks({ query, page, sort, signal }),
    [query, page, sort],
  );
  const { data, loading, error, retry } = useFetch(isActive ? fetcher : null);

  return { results: data?.books ?? [], total: data?.total ?? 0, loading, error, retry };
}
