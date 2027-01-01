// The YouTube player loads only when the visitor presses play, so the page stays fast on phones.
for (const box of document.querySelectorAll('.player')) {
  const link = box.querySelector('a');
  link.addEventListener('click', e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const f = document.createElement('iframe');
    f.src = `https://www.youtube-nocookie.com/embed/${box.dataset.id}?autoplay=1&playsinline=1&rel=0`;
    f.title = box.dataset.title;
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    box.replaceChildren(f);
    f.focus();
  });
}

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
