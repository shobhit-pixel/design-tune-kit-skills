(() => {
  const tasks = [
    { id: 1, name: 'Review project brief', done: true },
    { id: 2, name: 'Prepare component inventory', done: false },
    { id: 3, name: 'Verify mobile experience', done: false }
  ];
  let nextId = 4, filter = 'all';
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  function render() {
    const query = $('search').value.trim().toLowerCase();
    $('total').textContent = String(tasks.length);
    $('open-count').textContent = String(tasks.filter(t => !t.done).length);
    $('done-count').textContent = String(tasks.filter(t => t.done).length);
    const visible = tasks.filter(t => (filter === 'all' || t.done === (filter === 'done')) && t.name.toLowerCase().includes(query));
    $('tasks').replaceChildren();
    for (const task of visible) {
      const item = document.createElement('li');
      const label = document.createElement('span'); label.textContent = task.name;
      const button = document.createElement('button'); button.type = 'button'; button.textContent = task.done ? 'Reopen' : 'Complete';
      button.setAttribute('aria-label', (task.done ? 'Reopen ' : 'Complete ') + task.name);
      button.addEventListener('click', () => { task.done = !task.done; render(); $('status').textContent = task.name + (task.done ? ' completed.' : ' reopened.'); const match = Array.from($('tasks').querySelectorAll('button')).find(b => b.getAttribute('aria-label').endsWith(task.name)); (match || document.querySelector('[data-filter][aria-pressed=true]')).focus(); });
      item.append(label, button); $('tasks').append(item);
    }
    $('empty').hidden = visible.length > 0;
  }
  $('search').addEventListener('input', render);
  document.querySelectorAll('[data-filter]').forEach(button => button.addEventListener('click', () => {
    filter = button.dataset.filter;
    document.querySelectorAll('[data-filter]').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    render();
  }));
  $('theme').addEventListener('click', () => {
    const dark = root.dataset.theme !== 'dark'; root.dataset.theme = dark ? 'dark' : 'light'; $('theme').textContent = dark ? 'Light mode' : 'Dark mode';
  });
  $('add').addEventListener('click', () => { $('form').reset(); $('dialog').showModal(); $('task-name').focus(); });
  $('cancel').addEventListener('click', () => $('dialog').close());
  $('dialog').addEventListener('close', () => $('add').focus());
  $('form').addEventListener('submit', event => {
    event.preventDefault();
    const name = $('task-name').value.trim();
    if (!name) { $('task-name').setCustomValidity('Enter a task name.'); $('task-name').reportValidity(); return; }
    tasks.push({ id: nextId++, name, done: false });
    $('search').value = ''; filter = 'all'; document.querySelectorAll('[data-filter]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === 'all')));
    render(); $('dialog').close(); $('status').textContent = name + ' created.';
  });
  $('task-name').addEventListener('input', () => $('task-name').setCustomValidity(''));
  render();
})();
