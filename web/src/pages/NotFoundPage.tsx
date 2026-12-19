import { Link } from 'react-router-dom';
export function NotFoundPage() { return <main className="page page--narrow"><h1>Страница не найдена</h1><p>Такого адреса нет.</p><Link to="/books">Вернуться в каталог</Link></main>; }
