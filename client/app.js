const projectForm = document.getElementById('project-form');
const shotForm = document.getElementById('shot-form');
const projectList = document.getElementById('project-list');
const shotTable = document.getElementById('shot-table');
const shotProjectSelect = document.getElementById('shot-project');

let projectsById = {};

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.error || 'Request failed');
  }
  return response.json();
}

async function loadProjects() {
  const projects = await api('/api/projects');
  projectsById = Object.fromEntries(projects.map((p) => [String(p.id), p]));

  projectList.innerHTML = '';
  shotProjectSelect.innerHTML = '<option value="">Select project</option>';

  projects.forEach((p) => {
    const item = document.createElement('li');
    item.textContent = `${p.name} • ${p.status}${p.due_date ? ` • due ${p.due_date}` : ''}`;
    projectList.appendChild(item);

    const opt = document.createElement('option');
    opt.value = p.id;
    opt.textContent = `${p.name} (#${p.id})`;
    shotProjectSelect.appendChild(opt);
  });
}

async function loadShots() {
  const shots = await api('/api/shots');
  shotTable.innerHTML = '';

  shots.forEach((s) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${s.shot_code}</td>
      <td>${s.department}</td>
      <td>${s.status}</td>
      <td>${s.artist || '-'}</td>
      <td>${projectsById[String(s.project_id)]?.name || `#${s.project_id}`}</td>
    `;
    shotTable.appendChild(tr);
  });
}

projectForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(projectForm);
  const payload = Object.fromEntries(formData.entries());
  try {
    await api('/api/projects', { method: 'POST', body: JSON.stringify(payload) });
    projectForm.reset();
    await loadProjects();
    await loadShots();
  } catch (error) {
    alert(error.message);
  }
});

shotForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(shotForm);
  const payload = Object.fromEntries(formData.entries());
  try {
    await api('/api/shots', { method: 'POST', body: JSON.stringify(payload) });
    shotForm.reset();
    await loadShots();
  } catch (error) {
    alert(error.message);
  }
});

(async function init() {
  await loadProjects();
  await loadShots();
})();
