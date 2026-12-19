import { Link } from 'react-router-dom';
import { getLoans } from '../api/loans';
import { EmptyState } from '../components/EmptyState';

export function LoansPage() {
  const loans = getLoans();
  return <main className="page page--narrow">
    <h1>Мои выдачи</h1>
    {loans.length === 0 ? <EmptyState>Список выдач пока пуст.</EmptyState> : <ul className="loan-list">
      {loans.map((loan) => <li key={loan.id} className="panel">
        <strong>{loan.readerName}</strong><span>Книга №{loan.bookId}</span><span>{loan.email}</span>
        <span>Выдана: {loan.issuedAt.toLocaleDateString('ru-RU')}</span>
        <span>Вернуть: {loan.dueDate.toLocaleDateString('ru-RU')}</span>
        <Link to={`/books/${loan.id}/edit`}>Редактировать</Link>
      </li>)}
    </ul>}
    <Link className="btn" to="/books/new">Оформить выдачу книги</Link>
  </main>;
}
