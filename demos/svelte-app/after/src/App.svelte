<script>
  let books = $state([
    { id: 1, title: 'Tidal Gardens', done: false },
    { id: 2, title: 'The Quiet Orchard', done: true },
  ]);
  let title = $state('');
  let error = $state('');
  let dark = $state(false);
  let finished = $derived(books.filter((book) => book.done).length);
  $effect(() => { document.documentElement.dataset.theme = dark ? 'dark' : 'light'; });
  function add(event) {
    event.preventDefault();
    if (!title.trim()) { error = 'Enter a title.'; return; }
    books.push({ id: books.length + 1, title: title.trim(), done: false });
    title = '';
    error = '';
  }
</script>

<main>
  <header><h1>Reading tracker</h1><button onclick={() => (dark = !dark)}>{dark ? 'Light mode' : 'Dark mode'}</button></header>
  <p>{finished} of {books.length} finished</p>
  <ul>
    {#each books as book (book.id)}
      <li><label><input type="checkbox" bind:checked={book.done} /> {book.title}</label></li>
    {/each}
  </ul>
  <form onsubmit={add}>
    <label>New title <input bind:value={title} /></label>
    <button>Add book</button>
    <p role="alert">{error}</p>
  </form>
</main>
