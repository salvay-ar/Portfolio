//animac. 1 (aparición de secciones al hacer scroll (IntersectionObserver))
const io = new IntersectionObserver((entries) => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); } });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));

//animac. 2 (círculos de skills que se llenan + contador de porcentaje)
const CIRC = 264; // circf. r=42 (2·π·42)
const skillObs = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target, pct = +el.dataset.pct;
    el.querySelector('.fg').style.strokeDashoffset = CIRC - (CIRC * pct / 100);
    const label = el.querySelector('.pct');
    let n = 0;
    const t = setInterval(() => { n = Math.min(n + 2, pct); label.textContent = n + '%'; if (n >= pct) clearInterval(t); }, 25);
    skillObs.unobserve(el);
  });
}, { threshold: 0.5 });
document.querySelectorAll('.skill').forEach(el => skillObs.observe(el));

//lightbox de la galería (carga la obra clickeada en el modal)
const lb = document.getElementById('lightbox');
if (lb) {
  lb.addEventListener('show.bs.modal', (ev) => {
    const t = ev.relatedTarget;
    lb.querySelector('img').src = t.dataset.src;
    lb.querySelector('.lb-title').textContent = t.dataset.title;
  });
}

// Iframe de Figma: se carga recién al abrir la ventana y se vacía al cerrarla
const fm = document.getElementById('figmaModal');
if (fm) {
  fm.addEventListener('show.bs.modal', ev => {
    fm.querySelector('iframe').src = 'https://www.figma.com/embed?embed_host=share&url=' + ev.relatedTarget.dataset.figma;
  });
  fm.addEventListener('hidden.bs.modal', () => { fm.querySelector('iframe').src = 'about:blank'; });
}
