const lyrics = document.querySelector('.lyrics');
let size = 22;
for (const b of document.querySelectorAll('[data-step]')) {
  b.addEventListener('click', () => {
    size = Math.min(38, Math.max(18, size + Number(b.dataset.step)));
    lyrics.style.setProperty('--size', size + 'px');
  });
}

const share = document.querySelector('#share');
if (share) share.href = 'https://wa.me/?text=' + encodeURIComponent(document.querySelector('h1').textContent.trim() + '\n' + location.href.split('#')[0]);

const q = document.querySelector('#q');
if (q) {
  const words = document.querySelector('#words'), popular = document.querySelector('#popular');
  const groups = [...document.querySelectorAll('.group')].filter((g) => g !== popular);
  const show = () => {
    const parts = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    const on = parts.length > 0 || words.checked;
    let n = 0;
    for (const g of groups) {
      let any = false;
      for (const li of g.querySelectorAll('li')) {
        const ok = (!words.checked || 'words' in li.dataset) && parts.every((p) => li.dataset.find.includes(p));
        li.hidden = !ok;
        if (ok) { n++; any = true; }
      }
      g.hidden = !any;
    }
    popular.hidden = document.querySelector('.chips').hidden = on;
    document.querySelector('#count').textContent = !on ? '' : n ? n + ' ಹಾಡುಗಳು' : 'ಯಾವ ಹಾಡೂ ಸಿಗಲಿಲ್ಲ. ಬೇರೆ ಪದ ಬಳಸಿ ನೋಡಿ.';
  };
  q.addEventListener('input', show);
  words.addEventListener('change', show);
  document.querySelector('.find').hidden = false;
  show();
}
