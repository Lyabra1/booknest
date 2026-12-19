import { z } from 'zod';

export const loanSchema = z.object({
  readerName: z.string().trim().min(2, 'Минимум 2 символа').max(80, 'Не более 80 символов'),
  email: z.string().trim().email('Проверьте формат e-mail'),
  bookId: z.coerce.number().int().positive('Выберите книгу'),
  issuedAt: z.string().pipe(z.coerce.date()),
  dueDate: z.string().pipe(z.coerce.date()),
  note: z.string().max(300, 'Не более 300 символов').optional(),
}).refine((value) => value.dueDate > value.issuedAt, {
  message: 'Дата возврата должна быть позже даты выдачи',
  path: ['dueDate'],
});

export type LoanFormInput = z.input<typeof loanSchema>;
export type LoanFormValues = z.infer<typeof loanSchema>;
