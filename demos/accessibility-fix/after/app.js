document.getElementById('feedback').addEventListener('submit', (event) => {
  event.preventDefault();
  const email = document.getElementById('email').value.trim();
  const message = document.getElementById('message').value.trim();
  const result = document.getElementById('result');
  if (!email.includes('@') || !message) { result.textContent = 'Add a valid email and a message.'; return; }
  result.textContent = 'Thank you. Your feedback was noted.';
});
