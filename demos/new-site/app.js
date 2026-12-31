const form = document.getElementById('booking');
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const name = document.getElementById('name');
  const result = document.getElementById('result');
  if (!name.value.trim()) { result.textContent = 'Enter your name to request a seat.'; name.focus(); return; }
  result.textContent = `Thanks, ${name.value.trim()}. Your ${document.getElementById('class').value} request is noted.`;
});
