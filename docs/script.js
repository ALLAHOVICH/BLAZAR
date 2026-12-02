(function () {
  const stars = document.getElementById('stars');
  if (stars) {
    const frag = document.createDocumentFragment();
    for (let i = 0; i < 140; i++) {
      const s = document.createElement('i');
      const size = Math.random() * 2 + 0.6;
      s.style.width = size + 'px';
      s.style.height = size + 'px';
      s.style.left = Math.random() * 100 + '%';
      s.style.top = Math.random() * 100 + '%';
      s.style.animationDelay = (Math.random() * 4).toFixed(2) + 's';
      frag.appendChild(s);
    }
    stars.appendChild(frag);
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add('in');
        observer.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));

  const tabs = document.getElementById('term-tabs');
  if (tabs) {
    tabs.addEventListener('click', (ev) => {
      const btn = ev.target.closest('button[data-tab]');
      if (!btn) return;
      tabs.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b === btn));
      ['t1', 't2'].forEach((id) => {
        const panel = document.getElementById(id);
        if (panel) panel.style.display = id === btn.dataset.tab ? '' : 'none';
      });
    });
    const second = document.getElementById('t2');
    if (second) second.style.display = 'none';
  }

  document.querySelectorAll('.spoiler').forEach((el) => {
    el.addEventListener('click', () => el.classList.add('open'));
  });

  const box = document.getElementById('lightbox');
  if (box) {
    const img = box.querySelector('img');
    const close = box.querySelector('.close');
    const closeBox = () => box.classList.remove('on');
    document.querySelectorAll('#gallery-grid figure').forEach((fig) => {
      fig.addEventListener('click', () => {
        const src = fig.querySelector('img');
        if (!src) return;
        img.src = src.src;
        img.alt = src.alt;
        box.classList.add('on');
      });
    });
    close.addEventListener('click', closeBox);
    box.addEventListener('click', (ev) => {
      if (ev.target === box) closeBox();
    });
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape') closeBox();
    });
  }
})();
