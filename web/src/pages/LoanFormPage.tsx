import { useNavigate, useParams } from 'react-router-dom';
import { LoanForm } from '../features/loans/LoanForm';

export function LoanFormPage() {
  const { bookId } = useParams();
  const navigate = useNavigate();
  const editing = bookId !== undefined;
  return <main className="page page--narrow">
    <h1>{editing ? 'Редактирование выдачи' : 'Выдача книги'}</h1>
    <LoanForm initialBookId={editing ? bookId : undefined} onSuccess={() => navigate('/loans', { replace: true })} />
  </main>;
}
