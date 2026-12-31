import { useState } from 'react';

const initial = [
  { id: 1, name: 'Runner bean', packets: 12 },
  { id: 2, name: 'Cornflower', packets: 4 },
  { id: 3, name: 'Winter lettuce', packets: 0 },
];

export default function App() {
  const [seeds, setSeeds] = useState(initial);
  const [query, setQuery] = useState('');
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [dark, setDark] = useState(false);
  const visible = seeds.filter((s) => s.name.toLowerCase().includes(query.toLowerCase()));
  const borrow = (id) => setSeeds(seeds.map((s) => (s.id === id ? { ...s, packets: s.packets - 1 } : s)));
  const add = (event) => {
    event.preventDefault();
    if (!name.trim()) { setError('Enter a seed name.'); return; }
    setSeeds([...seeds, { id: seeds.length + 1, name: name.trim(), packets: 1 }]);
    setName(''); setError('');
  };
  return (
    <main className={dark ? 'app dark' : 'app'}>
      <header>
        <h1>Seed library</h1>
        <button onClick={() => setDark(!dark)}>{dark ? 'Light mode' : 'Dark mode'}</button>
      </header>
      <label>Search <input value={query} onChange={(e) => setQuery(e.target.value)} /></label>
      <ul>
        {visible.map((seed) => (
          <li key={seed.id} className="card">
            <strong>{seed.name}</strong>
            <span className="count">{seed.packets} packets</span>
            <button disabled={seed.packets === 0} onClick={() => borrow(seed.id)} aria-label={`Borrow ${seed.name}`}>Borrow</button>
          </li>
        ))}
      </ul>
      <form onSubmit={add}>
        <label>New seed <input value={name} onChange={(e) => setName(e.target.value)} /></label>
        <button className="primary">Add seed</button>
        <p role="alert" className="error">{error}</p>
      </form>
    </main>
  );
}
