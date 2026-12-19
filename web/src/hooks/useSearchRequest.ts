import { useCallback, useState } from 'react';
import type { SearchRequest, SortKey } from '../types';
import { useDebounce } from './useDebounce';

const DEBOUNCE_MS = 350;
const INITIAL: SearchRequest = { query: '', sort: 'relevance', page: 1 };

export function useSearchRequest() {
  const [text, setText] = useState('');
  const [request, setRequest] = useState<SearchRequest>(INITIAL);

  // Поисковый запрос меняется, только когда набор закончился (пауза 350 мс).
  const commitQuery = useCallback((query: string) => {
    setRequest((prev) => (prev.query === query ? prev : { ...prev, query, page: 1 }));
  }, []);
  const debounced = useDebounce(commitQuery, DEBOUNCE_MS);

  const changeText = (next: string) => {
    setText(next);
    debounced.schedule(next.trim());
  };

  // Enter ищет сразу, не дожидаясь паузы.
  const submit = () => {
    debounced.cancel();
    setRequest((prev) => ({ ...prev, query: text.trim(), page: 1 }));
  };

  const changeSort = (sort: SortKey) => {
    debounced.cancel();
    setRequest((prev) => ({ ...prev, query: text.trim(), sort, page: 1 }));
  };

  const changePage = (page: number) => {
    setRequest((prev) => ({ ...prev, page }));
  };

  const reset = () => {
    debounced.cancel();
    setText('');
    setRequest(INITIAL);
  };

  return { text, request, changeText, submit, changeSort, changePage, reset };
}
