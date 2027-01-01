const lyrics = document.querySelector('.lyrics');
if (lyrics) {
  let size = 22;
  for (const b of document.querySelectorAll('[data-step]')) {
    b.addEventListener('click', () => {
      size = Math.min(38, Math.max(18, size + Number(b.dataset.step)));
      lyrics.style.setProperty('--size', size + 'px');
    });
  }
  const share = document.querySelector('#share');
  share.href = 'https://wa.me/?text=' + encodeURIComponent(document.querySelector('h1').textContent.trim() + '\n' + location.href.split('#')[0]);
}
