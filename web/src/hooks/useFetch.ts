import { useCallback, useEffect, useState } from 'react';
import { isAbortError } from '../api/client';
import { toErrorInfo } from '../lib/errors';
import type { ErrorInfo } from '../types';

// Функция загрузки получает сигнал отмены и возвращает промис с данными.
export type Fetcher<T> = (signal: AbortSignal) => Promise<T>;

export interface FetchResult<T> {
  data: T | null;
  loading: boolean;
  error: ErrorInfo | null;
  retry: () => void;
}

// Последний полученный ответ и запрос, для которого он получен.
interface Settled<T> {
  fetcher: Fetcher<T>;
  attempt: number;
  data: T | null;
  error: ErrorInfo | null;
}

// Универсальная загрузка данных. fetcher должен быть стабильным (useCallback): новая функция = новый запрос.
// Если передать null, загрузка не выполняется (например, пока поисковый запрос слишком короткий).
export function useFetch<T>(fetcher: Fetcher<T> | null): FetchResult<T> {
  const [attempt, setAttempt] = useState(0);
  const [settled, setSettled] = useState<Settled<T> | null>(null);

  useEffect(() => {
    if (fetcher === null) {
      return undefined;
    }
    const controller = new AbortController();
    fetcher(controller.signal)
      .then((data) => setSettled({ fetcher, attempt, data, error: null }))
      .catch((error: unknown) => {
        if (isAbortError(error)) {
          return; // запрос отменили мы сами, это не ошибка для пользователя
        }
        setSettled({ fetcher, attempt, data: null, error: toErrorInfo(error) });
      });
    // Очистка: когда запрос сменился или компонент ушёл, старый запрос отменяется.
    return () => controller.abort();
  }, [fetcher, attempt]);

  const retry = useCallback(() => setAttempt((value) => value + 1), []);

  if (fetcher === null) {
    return { data: null, loading: false, error: null, retry };
  }
  // «Загрузка» вычисляется: ответа нет или он относится к другому (старому) запросу.
  if (settled === null || settled.fetcher !== fetcher || settled.attempt !== attempt) {
    return { data: null, loading: true, error: null, retry };
  }
  return { data: settled.data, loading: false, error: settled.error, retry };
}
