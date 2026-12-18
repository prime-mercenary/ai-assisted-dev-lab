document.querySelectorAll('[data-submit]').forEach(select => {
  select.onchange = () => select.form.requestSubmit();
});
const help = document.querySelector('#help');
document.querySelector('[data-open]').onclick = () => help.showModal();
document.querySelector('[data-close]').onclick = () => help.close();
help.onclick = e => {
  const box = help.getBoundingClientRect();
  if (e.clientX < box.left || e.clientX > box.right ||
      e.clientY < box.top || e.clientY > box.bottom) help.close();
};
const mode = document.querySelector('#mode');
if (mode) {
  const update = () => {
    document.querySelector('#sections').hidden = mode.value !== 'sections';
    document.querySelector('#distribution').hidden = mode.value !== 'distribution';
  };
  mode.onchange = update;
  update();
}
const search = document.querySelector('[type="search"]');
if (search) {
  const rows = [...document.querySelectorAll('[data-search]')];
  const filter = () => {
    const text = search.value.toLowerCase().trim();
    for (const row of rows) row.hidden = !row.dataset.search.toLowerCase().includes(text);
    document.querySelector('#empty').hidden = rows.some(row => !row.hidden);
  };
  search.oninput = filter;
  filter();
}
