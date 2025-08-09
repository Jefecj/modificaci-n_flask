// URL base del backend
const API_BASE = "http://127.0.0.1:5000";
const API_URL  = `${API_BASE}/alumnos`;

// Atajos de elementos
const $ = (s) => document.querySelector(s);
const form = $("#alumno-form");
const cancelarBtn = $("#cancelar");
const tablaBody = $("#tabla tbody");
const formTitle = $("#form-title");

// Estado
let editando = false;

// Util: fetch JSON con manejo de errores
async function fetchJSON(url, options) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let msg = "";
    try { msg = await res.text(); } catch { /* ignore */ }
    throw new Error(msg || `Error HTTP ${res.status}`);
  }
  // 204 No Content
  return res.status === 204 ? null : res.json();
}

// Render listado
async function cargarAlumnos() {
  const data = await fetchJSON(API_URL);
  tablaBody.innerHTML = "";
  data.forEach((a) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${a.id}</td>
      <td>${a.nombre}</td>
      <td>${a.apellido}</td>
      <td>${a.edad}</td>
      <td class="actions-cell">
        <div class="row-actions">
          <button class="btn ghost" data-editar="${a.id}">Editar</button>
          <button class="danger" data-eliminar="${a.id}">Eliminar</button>
        </div>
      </td>
    `;
    tablaBody.appendChild(tr);
  });
}

// Submit (agregar o editar)
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const alumno = {
    nombre: form.nombre.value.trim(),
    apellido: form.apellido.value.trim(),
    edad: parseInt(form.edad.value, 10),
  };

  // Validación mínima
  if (!alumno.nombre || !alumno.apellido || Number.isNaN(alumno.edad)) {
    alert("Completa todos los campos. Edad debe ser un número.");
    return;
  }

  try {
    if (editando) {
      const id = form.id.value;
      await fetchJSON(`${API_URL}/${id}`, {
        method: "PUT",
        body: JSON.stringify(alumno),
      });
      editarOff();
    } else {
      await fetchJSON(API_URL, {
        method: "POST",
        body: JSON.stringify(alumno),
      });
    }
    form.reset();
    await cargarAlumnos();
  } catch (err) {
    alert("Error al guardar: " + err.message);
  }
});

// Clicks en tabla (editar / eliminar)
tablaBody.addEventListener("click", async (e) => {
  const idEditar = e.target.dataset.editar;
  const idEliminar = e.target.dataset.eliminar;

  if (idEditar) {
    try {
      const alumno = await fetchJSON(`${API_URL}/${idEditar}`);
      form.id.value = alumno.id;
      form.nombre.value = alumno.nombre;
      form.apellido.value = alumno.apellido;
      form.edad.value = alumno.edad;
      editarOn();
    } catch (err) {
      alert("Error al cargar alumno: " + err.message);
    }
  }

  if (idEliminar) {
    if (!confirm("¿Eliminar este alumno?")) return;
    try {
      await fetchJSON(`${API_URL}/${idEliminar}`, { method: "DELETE" });
      await cargarAlumnos();
    } catch (err) {
      alert("Error al eliminar: " + err.message);
    }
  }
});

// Cancelar edición
cancelarBtn.addEventListener("click", () => {
  editarOff();
  form.reset();
});

// Helpers de estado edición
function editarOn() {
  editando = true;
  formTitle.textContent = "Editar alumno";
  cancelarBtn.hidden = false;
}
function editarOff() {
  editando = false;
  formTitle.textContent = "Agregar alumno";
  cancelarBtn.hidden = true;
  form.id.value = "";
}

// Init
cargarAlumnos().catch((err) =>
  alert("Error cargando alumnos: " + err.message)
);
