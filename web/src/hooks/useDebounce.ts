import { useCallback, useEffect, useRef } from 'react';

export interface Debounced<A extends unknown[]> {
  schedule: (...args: A) => void; // отложить вызов; предыдущий отложенный вызов отменяется
  cancel: () => void; // отменить отложенный вызов
}

// Откладывает вызов callback на delayMs. Каждый новый schedule отменяет прошлый таймер,
// поэтому callback срабатывает один раз, когда пауза между вызовами достигла delayMs.
export function useDebounce<A extends unknown[]>(callback: (...args: A) => void, delayMs: number): Debounced<A> {
  const timerRef = useRef<number | null>(null);
  const callbackRef = useRef(callback);

  // Всегда вызываем самую свежую версию callback, не пересоздавая schedule.
  useEffect(() => {
    callbackRef.current = callback;
  });

  const cancel = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
  }, []);

  const schedule = useCallback(
    (...args: A) => {
      cancel();
      timerRef.current = window.setTimeout(() => {
        timerRef.current = null;
        callbackRef.current(...args);
      }, delayMs);
    },
    [cancel, delayMs],
  );

  // При уходе со страницы отменяем отложенный вызов.
  useEffect(() => cancel, [cancel]);

  return { schedule, cancel };
}
