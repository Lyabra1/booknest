import { useForm, type Resolver } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { ApiError } from '../../api/client';
import { getLoan, saveLoan } from '../../api/loans';
import { loanSchema, type LoanFormInput, type LoanFormValues } from './loanSchema';
import { Button } from '../../components/Button';

interface LoanFormProps { initialBookId?: string; onSuccess: (id: number) => void; }
const today = new Date().toISOString().slice(0, 10);
const due = new Date(Date.now() + 14 * 86400000).toISOString().slice(0, 10);

export function LoanForm({ initialBookId, onSuccess }: LoanFormProps) {
  const editingId = initialBookId === undefined ? undefined : Number(initialBookId);
  const stored = editingId === undefined ? undefined : getLoan(editingId);
  const asDateInput = (value: Date) => value.toISOString().slice(0, 10);
  const existing: LoanFormInput | undefined = stored ? { ...stored, issuedAt: asDateInput(stored.issuedAt), dueDate: asDateInput(stored.dueDate) } : undefined;
  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } = useForm<LoanFormInput, unknown, LoanFormValues>({
    resolver: zodResolver(loanSchema) as unknown as Resolver<LoanFormInput, unknown, LoanFormValues>,
    mode: 'onBlur',
    defaultValues: existing ?? { readerName: '', email: '', bookId: editingId ?? undefined, issuedAt: today, dueDate: due, note: '' },
  });
  const submit = async (values: LoanFormValues) => {
    try { const saved = await saveLoan(values, editingId); onSuccess(saved.id); }
    catch (error) {
      if (error instanceof ApiError && error.status === 422) {
        const detail = (error as ApiError & { details?: { detail?: Array<{ loc?: string[]; msg?: string }> } }).details?.detail ?? [];
        for (const issue of detail) {
          const field = issue.loc?.at(-1);
          if (field === 'readerName' || field === 'email' || field === 'bookId' || field === 'issuedAt' || field === 'dueDate' || field === 'note') setError(field, { message: issue.msg ?? 'Некорректное значение' });
        }
        return;
      }
      if (error instanceof ApiError && error.status === 409) { setError('bookId', { message: 'Эта книга уже выдана' }); return; }
      setError('root', { message: 'Не удалось сохранить запись. Попробуйте позже.' });
    }
  };
  const fieldError = (name: keyof LoanFormValues) => errors[name]?.message;
  return <form className="form loan-form" noValidate onSubmit={handleSubmit(submit)}>
    <label htmlFor="readerName">Имя читателя</label>
    <input id="readerName" {...register('readerName')} aria-invalid={!!errors.readerName} aria-describedby={errors.readerName ? 'readerName-error' : undefined} />
    {fieldError('readerName') && <p id="readerName-error" role="alert">{fieldError('readerName')}</p>}

    <label htmlFor="email">E-mail</label>
    <input id="email" type="email" {...register('email')} aria-invalid={!!errors.email} aria-describedby={errors.email ? 'email-error' : undefined} />
    {fieldError('email') && <p id="email-error" role="alert">{fieldError('email')}</p>}

    <label htmlFor="bookId">ID книги</label>
    <input id="bookId" type="number" min="1" {...register('bookId')} aria-invalid={!!errors.bookId} aria-describedby={errors.bookId ? 'bookId-error' : 'bookId-hint'} />
    <p id="bookId-hint">Для проверки конфликта 409 укажите 999; для проверки 422 используйте адрес с доменом @invalid.test.</p>
    {fieldError('bookId') && <p id="bookId-error" role="alert">{fieldError('bookId')}</p>}

    <label htmlFor="issuedAt">Дата выдачи</label>
    <input id="issuedAt" type="date" {...register('issuedAt')} aria-invalid={!!errors.issuedAt} aria-describedby={errors.issuedAt ? 'issuedAt-error' : undefined} />
    {fieldError('issuedAt') && <p id="issuedAt-error" role="alert">{fieldError('issuedAt')}</p>}

    <label htmlFor="dueDate">Дата возврата</label>
    <input id="dueDate" type="date" {...register('dueDate')} aria-invalid={!!errors.dueDate} aria-describedby={errors.dueDate ? 'dueDate-error' : undefined} />
    {fieldError('dueDate') && <p id="dueDate-error" role="alert">{fieldError('dueDate')}</p>}

    <label htmlFor="note">Примечание</label>
    <textarea id="note" rows={3} {...register('note')} aria-invalid={!!errors.note} aria-describedby={errors.note ? 'note-error' : undefined} />
    {fieldError('note') && <p id="note-error" role="alert">{fieldError('note')}</p>}

    {errors.root && <p className="status status--error" role="alert">{errors.root.message}</p>}
    <Button type="submit" disabled={isSubmitting}>{isSubmitting ? 'Сохраняем…' : 'Сохранить'}</Button>
  </form>;
}
