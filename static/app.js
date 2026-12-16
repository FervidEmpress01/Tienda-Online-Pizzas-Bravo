/**
 * Lógica de interfaz para HU-01: Personalización y armado de pizza.
 * Conecta la vista HTML con los endpoints del backend en Python:
 * - POST /api/calcular-precio (actualización en tiempo real)
 * - POST /api/carrito (validación y agregado al carrito)
 */

const form = document.getElementById("pizza-form");
const resumenTamano = document.getElementById("resumen-tamano");
const resumenMasa = document.getElementById("resumen-masa");
const resumenIngredientes = document.getElementById("resumen-ingredientes");
const precioTotalEl = document.getElementById("precio-total");
const alertaEl = document.getElementById("mensaje-validacion");
const listaCarritoEl = document.getElementById("lista-carrito");
const contadorCarritoEl = document.getElementById("carrito-contador");

function obtenerSeleccionActual() {
  const tamanoInput = form.querySelector('input[name="tamano"]:checked');
  const masaInput = form.querySelector('input[name="masa"]:checked');
  const ingredientesInputs = form.querySelectorAll('input[name="ingredientes"]:checked');

  return {
    tamano: tamanoInput ? tamanoInput.value : null,
    masa: masaInput ? masaInput.value : null,
    ingredientes: Array.from(ingredientesInputs).map((el) => el.value),
  };
}

function mostrarAlerta(mensaje, tipo = "error") {
  alertaEl.textContent = mensaje;
  alertaEl.className = `alert ${tipo}`;
}

function ocultarAlerta() {
  alertaEl.textContent = "";
  alertaEl.className = "alert hidden";
}

function actualizarResumenVisual(seleccion) {
  resumenTamano.textContent = seleccion.tamano || "Sin seleccionar";
  resumenMasa.textContent = seleccion.masa || "Sin seleccionar";
  resumenIngredientes.textContent =
    seleccion.ingredientes.length > 0 ? seleccion.ingredientes.join(", ") : "Ninguno";
}

async function actualizarPrecioTiempoReal() {
  const seleccion = obtenerSeleccionActual();
  actualizarResumenVisual(seleccion);
  ocultarAlerta();

  try {
    const response = await fetch("/api/calcular-precio", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(seleccion),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      mostrarAlerta(errorData.detail || "No se pudo calcular el precio.", "error");
      return;
    }

    const data = await response.json();
    precioTotalEl.textContent = `$${Number(data.precio_total).toFixed(2)}`;
  } catch (err) {
    mostrarAlerta("Error de conexión al calcular el precio.", "error");
  }
}

function renderizarCarrito(carrito) {
  contadorCarritoEl.textContent = String(carrito.length);

  if (!carrito.length) {
    listaCarritoEl.innerHTML =
      '<li class="cart-empty">Aún no has añadido pizzas al carrito.</li>';
    return;
  }

  listaCarritoEl.innerHTML = carrito
    .map((item) => {
      const extras =
        item.ingredientes && item.ingredientes.length > 0
          ? `Extras: ${item.ingredientes.join(", ")}`
          : "Sin ingredientes extra";

      return `
        <li class="cart-item">
          <div>
            <strong>Pizza ${item.tamano} · Masa ${item.masa}</strong>
            <small>${extras}</small>
          </div>
          <span>$${Number(item.precio_total).toFixed(2)}</span>
        </li>
      `;
    })
    .join("");
}

if (form) {
  form.addEventListener("change", actualizarPrecioTiempoReal);

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    ocultarAlerta();

    const seleccion = obtenerSeleccionActual();

    try {
      const response = await fetch("/api/carrito", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(seleccion),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        mostrarAlerta(
          data.detail || "Debes seleccionar un tamaño y un tipo de masa antes de añadir al carrito.",
          "error"
        );
        return;
      }

      if (Array.isArray(data.carrito)) {
        renderizarCarrito(data.carrito);
      }

      mostrarAlerta("¡Pizza añadida al carrito correctamente!", "success");
    } catch (err) {
      mostrarAlerta("Error de conexión al añadir al carrito.", "error");
    }
  });
}
