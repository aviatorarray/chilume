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

const today = document.querySelector(`[data-day="${new Date().getDay()}"]`);
if (today) today.hidden = document.querySelector('#today').hidden = false;

const q = document.querySelector('#q');
if (q) {
  const found = document.querySelector('#found'), sections = document.querySelector('#sections'), count = document.querySelector('#count');
  const say = (kn, en) => (document.documentElement.lang === 'en' ? en : kn);
  let songs;
  const el = (tag, text) => Object.assign(document.createElement(tag), { textContent: text });
  const show = async () => {
    const parts = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    found.hidden = !parts.length;
    sections.hidden = parts.length > 0;
    if (!parts.length) { count.textContent = ''; return; }
    try {
      songs ??= fetch('search.json').then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); });
      const all = await songs;
      if (parts.join() !== q.value.toLowerCase().split(/\s+/).filter(Boolean).join()) return;
      const hits = all.filter((s) => parts.every((p) => s[5].includes(p)));
      found.replaceChildren(...hits.map(([name, url, id, time, words]) => {
        const li = el('li', ''), a = el('a', ''), text = el('span', name), small = el('small', time + ' ');
        a.href = url;
        a.append(Object.assign(new Image(320, 180), { src: `https://i.ytimg.com/vi/${id}/mqdefault.jpg`, alt: '', loading: 'lazy' }), text);
        if (words) small.append(el('em', say('ಸಾಹಿತ್ಯ ಸಹಿತ', 'With lyrics')));
        text.append(small);
        li.append(a);
        return li;
      }));
      count.textContent = hits.length ? say(hits.length + ' ಹಾಡುಗಳು', hits.length === 1 ? '1 song' : hits.length + ' songs') : say('ಯಾವ ಹಾಡೂ ಸಿಗಲಿಲ್ಲ. ಬೇರೆ ಪದ ಬಳಸಿ ನೋಡಿ.', 'No song found. Try another word.');
    } catch {
      songs = undefined;
      found.hidden = true;
      sections.hidden = false;
      count.textContent = say('ಹುಡುಕಲು ಆಗಲಿಲ್ಲ. ಇಂಟರ್ನೆಟ್ ನೋಡಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.', 'The search did not work. Check the internet and try again.');
    }
  };
  q.addEventListener('input', show);
  document.querySelector('.find').hidden = false;
}
