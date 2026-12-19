import { ApiError } from './client';
import type { LoanFormValues } from '../features/loans/loanSchema';

export interface LoanRecord extends LoanFormValues { id: number; }
const STORAGE_KEY = 'booknest.loans';
function readLoans(): LoanRecord[] {
  try {
    const raw: unknown = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '[]');
    if (!Array.isArray(raw)) return [];
    return (raw as LoanRecord[]).map((item) => ({ ...item, issuedAt: new Date(String(item.issuedAt)), dueDate: new Date(String(item.dueDate)) }));
  } catch { return []; }
}
function writeLoans(items: LoanRecord[]) { localStorage.setItem(STORAGE_KEY, JSON.stringify(items)); }

// Учебная API-заглушка: специальные значения позволяют проверить ответы 422 и 409.
export function getLoans(): LoanRecord[] { return readLoans(); }
export function getLoan(id: number): LoanRecord | undefined { return readLoans().find((item) => item.id === id); }

export async function saveLoan(values: LoanFormValues, editingId?: number): Promise<LoanRecord> {
  await new Promise((resolve) => window.setTimeout(resolve, 250));
  const issues: Array<{ loc: string[]; msg: string }> = [];
  if (values.email.endsWith('@invalid.test')) issues.push({ loc: ['body', 'email'], msg: 'Этот адрес отклонён сервером' });
  const issueDay = new Date(values.issuedAt.getFullYear(), values.issuedAt.getMonth(), values.issuedAt.getDate());
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  if (issueDay < today) issues.push({ loc: ['body', 'issuedAt'], msg: 'Дата выдачи не может быть в прошлом' });
  if (issues.length > 0) throw Object.assign(new ApiError(422, 'Проверьте данные формы'), { details: { detail: issues } });
  if (values.bookId === 999) throw Object.assign(new ApiError(409, 'Книга уже выдана'), { details: { detail: [] } });
  const records = readLoans();
  const id = editingId ?? Math.max(0, ...records.map((item) => item.id)) + 1;
  const record: LoanRecord = { ...values, id };
  writeLoans(editingId === undefined ? [...records, record] : records.map((item) => item.id === id ? record : item));
  return record;
}
