const view = document.querySelector('#view');
const buttons = document.querySelectorAll('button');
const filter = document.querySelector('select');
const format = x => x.toFixed(1).replace('-', '−');
const delta = x => (x > 0 ? '+' : '') + format(x);
let state;
function render() {
  const skill = document.querySelector('button[aria-pressed=true]').textContent;
  const sex = filter.value;
  const {levels, gaps} = state[skill][sex];
  const rows = Object.entries(levels).map(([group, [a, b, change]], i) => {
    const bar = '<div class="track" aria-hidden="true" style="--a:' + a + '%;--b:' + b + '%"><i></i></div>';
    return '<tr class="' + ([1,3].includes(i) ? 'divider' : '') + '"><th scope="row">' + group +
      '</th><td class="plot">' + bar + '</td><td>' + format(a) + '%</td><td>' + format(b) +
      '%</td><td>' + delta(change) + '</td></tr>';
  });
  const contrasts = Object.entries(gaps).map(([name, [a,b,c]]) =>
    '<tr><th scope="row">' + name + '</th><td>' + format(a) + '</td><td>' + format(b) +
    '</td><td>' + delta(c) + '</td></tr>');
  const head = '<th scope="col"><i class="old"></i>2019</th><th scope="col"><i class="new"></i>2024–25</th><th scope="col">Δ (pp)</th></tr></thead>';
  view.innerHTML = '<h2>Foundational ' + skill.toLowerCase() + ' · ' + (sex === 'All' ? 'All children' : sex) +
    '</h2><table aria-label="Share demonstrating the skill"><thead><tr><th scope="col">Group</th>' +
    '<th class="plot"><span>0%</span><span>50%</span><span>100%</span></th>' + head +
    '<tbody>' + rows.join('') + '</tbody></table><h2>Gaps in percentage points</h2>' +
    '<table aria-label="Percentage point gaps"><thead><tr><th scope="col">Comparison</th>' + head +
    '<tbody>' + contrasts.join('') + '</tbody></table>';
}
fetch('analysis.json').then(r => r.json()).then(data => {
  state = data;
  buttons.forEach(btn => btn.onclick = () => {
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    render();
  });
  filter.onchange = render;
  render();
}).catch(() => { view.textContent = 'Chart unavailable. Download the CSV tables or the brief below.'; });
