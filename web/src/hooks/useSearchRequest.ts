import { useCallback, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import type { SearchRequest, SortKey } from '../types';
import { sanitizeSort } from '../lib/books';
import { useDebounce } from './useDebounce';

const DEBOUNCE_MS = 350;

export function useSearchRequest() {
  const [params, setParams] = useSearchParams();
  const query = (params.get('q') ?? '').trim();
  const sort = sanitizeSort(params.get('sort') ?? 'relevance');
  const rawPage = Number(params.get('page') ?? '1');
  const page = Number.isInteger(rawPage) && rawPage > 0 ? rawPage : 1;

  const request: SearchRequest = { query, sort, page };
  const [draft, setDraft] = useState({ sourceQuery: query, value: query });

  // Синхронизируем черновик при изменении URL (в том числе Back/Forward).
  // Условное обновление во время render не создаёт дополнительный эффект.
  if (draft.sourceQuery !== query) {
    setDraft({ sourceQuery: query, value: query });
  }

  const text = draft.value;

  const update = useCallback((changes: Partial<SearchRequest>) => {
    setParams((previous) => {
      const next = new URLSearchParams(previous);
      const values = { query, sort, page, ...changes };

      if (values.query) next.set('q', values.query);
      else next.delete('q');

      if (values.sort !== 'relevance') next.set('sort', values.sort);
      else next.delete('sort');

      if (values.page > 1) next.set('page', String(values.page));
      else next.delete('page');

      return next;
    }, { replace: true });
  }, [page, query, setParams, sort]);

  const commitQuery = useCallback((value: string) => {
    update({ query: value, page: 1 });
  }, [update]);

  const debounced = useDebounce(commitQuery, DEBOUNCE_MS);

  const changeText = (value: string) => {
    setDraft({ sourceQuery: query, value });
    debounced.schedule(value.trim());
  };

  const submit = () => {
    debounced.cancel();
    update({ query: text.trim(), page: 1 });
  };

  const changeSort = (next: SortKey) => {
    debounced.cancel();
    update({ query: text.trim(), sort: next, page: 1 });
  };

  const changePage = (next: number) => update({ page: next });

  const reset = () => {
    debounced.cancel();
    setDraft({ sourceQuery: '', value: '' });
    setParams(new URLSearchParams(), { replace: true });
  };

  return { text, request, changeText, submit, changeSort, changePage, reset };
}
