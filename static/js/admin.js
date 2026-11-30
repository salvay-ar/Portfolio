//modo edición
document.querySelectorAll('[data-admin]').forEach(btn => {
  btn.addEventListener('click', () => {
    const modal = document.getElementById('modal-' + btn.dataset.tipo);
    const form = modal.querySelector('form');
    const valores = JSON.parse(btn.dataset.valores || '{}');//datos actuales (editar) o por defecto (agregar)
    form.reset();
    form.action = btn.dataset.action;
    modal.querySelector('.modal-title').textContent =
      (btn.dataset.id ? 'Editar ' : 'Agregar ') + form.dataset.titulo;
    form.querySelectorAll('input[name], textarea[name], select[name]').forEach(el => {
      if (el.type === 'file' || el.name === 'csrf_token') return;
      if (valores[el.name] !== undefined) el.value = valores[el.name];
      else if (el.tagName === 'SELECT') el.selectedIndex = 0;
    });
    bootstrap.Modal.getOrCreateInstance(modal).show();
  });
});
