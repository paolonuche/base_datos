
function togglePassword() {
    const input = document.getElementById("contrasena");
    input.type = (input.type === "password") ? "text" : "password";
}

/////////////////////////////////////////////////////////////////////////////////////
//VALIDACION FORMULARIO HOMICIDIOS//
document.addEventListener('DOMContentLoaded', function() {
    const formulario = document.getElementById('formulario_homicidios');
    if (!formulario) return; // Si no existe, no hacer nada
    
    formulario.addEventListener('submit', function(event) {
        const inputs = formulario.querySelectorAll('input[type="text"], textarea');
        let formularioValido = true;
        let camposVacios = [];

        inputs.forEach(function(campo) {
            if (!campo.value.trim()) {
                formularioValido = false;
                camposVacios.push(campo.name || campo.placeholder || 'Campo sin nombre');
                campo.classList.add('campo-invalido');
            } else {
                campo.classList.remove('campo-invalido');
            }
        });

        if (!formularioValido) {
            event.preventDefault();
            alert('Por favor, completá todos los campos:\n' + camposVacios.join(', '));
        }
    });
});
////////////////////////////////////////////////////////////////////////////////////////
//VALIDAR DATOS HOMICIDIOS//
document.addEventListener("DOMContentLoaded", function () {
    const campoFecha = document.querySelector('input[name="fecha"]');
    const campoAnio = document.querySelector('input[name="anio"]');
    const campoMes = document.querySelector('input[name="mes"]');
    const campoFechaXDia = document.querySelector('input[name="fecha_x_dia"]');
    const campoDiaSemana = document.querySelector('input[name="dia_semana"]');
    const campoEstacion = document.querySelector('input[name="estacion"]');

    const meses = [
        "1", "2", "3", "4", "5", "6",
        "7", "8", "9", "10", "11", "12"
    ];

    const diasSemana = [
        "Domingo", "Lunes", "Martes", "Miércoles",
        "Jueves", "Viernes", "Sábado"
    ];

    function obtenerEstacion(dia, mes) {
        // Mes en formato numérico 1-12
        if ((mes === 12 && dia >= 21) || (mes <= 3 && (mes < 3 || (mes === 3 && dia < 21)))) {
            return "Verano";
        } else if ((mes === 3 && dia >= 21) || (mes < 6) || (mes === 6 && dia < 21)) {
            return "Otoño";
        } else if ((mes === 6 && dia >= 21) || (mes < 9) || (mes === 9 && dia < 21)) {
            return "Invierno";
        } else {
            return "Primavera";
        }
    }

    campoFecha.addEventListener("input", function () {
        let valor = campoFecha.value.trim();
        let partes = valor.split("/");

        if (partes.length === 3) {
            let dia = parseInt(partes[0], 10);
            let mes = parseInt(partes[1], 10);
            let anio = parseInt(partes[2], 10);

            if (!isNaN(dia) && !isNaN(mes) && !isNaN(anio)) {
                let fechaObj = new Date(anio, mes - 1, dia);

                // Llenar campos
                campoAnio.value = anio;
                campoMes.value = meses[mes - 1] || "";
                campoFechaXDia.value = valor;
                campoDiaSemana.value = diasSemana[fechaObj.getDay()] || "";
                campoEstacion.value = obtenerEstacion(dia, mes);
            }
        }
    });
});
////////////////////////////////////////////////////////////////////////////////////////
////////////////////////////////CONCATENAR CAMPOS///////////////////////////////////////
document.addEventListener("DOMContentLoaded", function () {
    const nombreInput = document.querySelector('input[name="nombre"]');
    const apellidoInput = document.querySelector('input[name="apellido"]');
    const edadInput = document.querySelector('input[name="edad"]');
    const nomApellidoInput = document.querySelector('input[name="nombre_apellido"]');

    function actualizarNomApellido() {
        const nombre = nombreInput.value.trim();
        const apellido = apellidoInput.value.trim();
        const edad = edadInput.value.trim();

        let texto = `${nombre} ${apellido}`.trim();
        if (edad) {
            texto += ` ${edad}`;
        }

        nomApellidoInput.value = texto;
    }

    // Detectar cambios en cualquiera de los tres campos
    nombreInput.addEventListener("input", actualizarNomApellido);
    apellidoInput.addEventListener("input", actualizarNomApellido);
    edadInput.addEventListener("input", actualizarNomApellido);
});

///////////////////////////////////////////////////////////////////////
/////////////////////////HORA DEL EVENTO DIURNO/NOCTURNO///////////////
document.addEventListener("DOMContentLoaded", function () {
    const horaExacta = document.querySelector('input[name="hora_exacta"]');
    const horaExacta2 = document.querySelector('input[name="hora_exacta2"]');
    const diurnoNoct = document.querySelector('input[name="diurno_noct"]');

    function actualizarHoraYTurno() {
        let valor = horaExacta.value.trim();

        // Copia directa a hora_exacta2
        horaExacta2.value = valor;

        // Extraer hora como número
        let partes = valor.split(":");
        if (partes.length >= 1) {
            let hora = parseInt(partes[0], 10);
            if (!isNaN(hora)) {
                // Lógica de diurno/nocturno (Argentina)
                if (hora >= 20 || hora <= 5) {
                    diurnoNoct.value = "Nocturno";
                } else {
                    diurnoNoct.value = "Diurno";
                }
            }
        }
    }

    // Actualizar en tiempo real
    horaExacta.addEventListener("input", actualizarHoraYTurno);
});
////////////////////////cuadro de dialogo de las tablas/////////////////////////////////////////
document.addEventListener("DOMContentLoaded", function () {
    const popup = document.getElementById("popupCelda");
    const contenidoCelda = document.getElementById("contenidoCelda");
    const cerrarBtn = document.getElementById("cerrar_modal");
    const tabla = document.querySelector(".tabla_registros tbody");

    tabla.addEventListener("click", function (e) {
        const celda = e.target.closest("td"); // detecta siempre el td clickeado

        // Si no se clickeó en una celda, salir
        if (!celda) return;

        // Si la celda es la de la botonera, salir
        if (celda.id === "botonera_tabla") return;

        // Si el clic fue sobre un botón dentro de cualquier celda, salir
        if (e.target.tagName.toLowerCase() === "button") return;

        // Mostrar solo el texto de la celda (sin botones)
        contenidoCelda.textContent = celda.textContent.trim();
        popup.showModal();
    });

    // Botón cerrar modal
    cerrarBtn.addEventListener("click", function () {
        popup.close();
    });
});

/////////////////////////DESPLEGABLES////////////////////////////////////////////////
document.addEventListener("DOMContentLoaded", () => {
  const sugerenciasGlobales = {
    lugar_hecho: [
      "Comercio", "Domicilio particular", "Establecimiento Público",
      "Interior de rodado", "Otro", "Sin datos",
      "Unidad penal o comisaría", "Vía pública"
    ],
    movil_nombre: [
      "Conflicto familiar", "Conflicto personal", "Conflicto vecinal",
      "Confrontación", "En ocasión de robo", "Femicidio",
      "Violencia familiar", "Sin determinar"
    ],
    subtipo_movil: [
      "ajuste_económico","ajuste_interpersonal","ajuste_venganza","civil",
      "compra estupefacientes","conflicto familiar","Conflicto por alquiler",
      "Conflicto Vecinal","confrontacion callejera","confrontacion vecinal",
      "cuñados","Deuda drogas","discusión_riña","drogas",
      "en comercios_locales públicos_afines","en vía pública","en vivienda",
      "entradera","Equívoco","Estupefacientes","Ex Parejas",
      "Exceso en legítima defensa","Exparejas","Femicidio","Filicidio",
      "hermanos","Legítima defensa","padres_hijos","padrastro","pareja",
      "parejas","parejas_convivientes","parricidio","policía Bs As en funciones",
      "policía Bs As franco de servicio","policia en funciones",
      "policía local franco de servicio","primos","riña_bandas",
      "riña_boliches","riña_callejera","robo de automotores",
      "servicio penitenciario franco de servicio","sin datos",
      "sin determinar","usurpacion"
    ],
    medio_empleado: [
      "Ahorcamiento","Arma blanca","Arma de fuego","Arma Impropia","Asfixia",
      "Atropellamiento","Botella","Caida","Estrangulamiento","Golpes","Incendio",
      "Intoxicacion","Otra arma","otros","Paro cardiorespiratorio",
      "Sin arma","Sin datos"
    ],
    participante:[
      "Víctima", "Agresor"
    ],
    sexo:[
      "Masculino","Femenino"
    ],
    f_judicial:[
        "Ufi 1","Ufi 4","Ufi 5","Ufi 6","Ufi 7","Ufi 13","Ufi 14","Flagrancia","Resp Penal Juvenil"
    ],
    rango_etareo:[
        "Menos de 15" ,"16 a 25", 
        "26 a 35","36 a 45",
        "36 a 50","46 a 55",
        "56 a 65","66 a 75","51 a 65", 
        "Más de 75","Sin datos"
    ]
    
    
  };

  function mostrarOpciones(campo, todas = false) {
    const input = document.getElementById(campo);
    const lista = document.getElementById(campo + "_desplegable");
    const valor = input.value.toLowerCase();
    lista.innerHTML = "";

    let opciones = sugerenciasGlobales[campo];

    if (!todas && valor.length > 0) {
      opciones = opciones.filter(opcion =>
        opcion.toLowerCase().includes(valor)
      );
    }

    opciones.forEach((opcion, index) => {
      const item = document.createElement("div");
      item.classList.add("sugerencia-item");
      item.textContent = opcion;
      item.dataset.index = index;
      item.addEventListener("click", () => {
        input.value = opcion;
        lista.innerHTML = "";
      });
      lista.appendChild(item);
    });

    // Resetear índice activo
    input.dataset.activeIndex = "-1";
  }

  function activarSugerencias(campo) {
    const input = document.getElementById(campo);
    const lista = document.getElementById(campo + "_desplegable");

    // Filtra al escribir
    input.addEventListener("input", () => {
      mostrarOpciones(campo);
    });

    // Teclas especiales
    input.addEventListener("keydown", (e) => {
      const items = lista.querySelectorAll(".sugerencia-item");
      let activeIndex = parseInt(input.dataset.activeIndex || "-1");

      if (e.key === "ArrowDown" && items.length > 0) {
        e.preventDefault();
        activeIndex = (activeIndex + 1) % items.length;
      } else if (e.key === "ArrowUp" && items.length > 0) {
        e.preventDefault();
        activeIndex = (activeIndex - 1 + items.length) % items.length;
      } else if (e.key === "Enter" && activeIndex >= 0) {
        e.preventDefault();
        items[activeIndex].click();
        return;
      } else if (e.altKey && e.key === "ArrowDown") {
        e.preventDefault();
        mostrarOpciones(campo, true);
        return;
      }

      // Marcar elemento activo
      items.forEach((item, idx) => {
        item.classList.toggle("sugerencia-activa", idx === activeIndex);
      });

      input.dataset.activeIndex = activeIndex;
    });

    // 🔹 Cerrar desplegable al hacer click fuera
    document.addEventListener("click", (e) => {
      if (!input.contains(e.target) && !lista.contains(e.target)) {
        lista.innerHTML = "";
      }
    });
  }

  ["lugar_hecho", "movil_nombre", "subtipo_movil", "medio_empleado","participante","sexo","f_judicial","rango_etareo"].forEach(activarSugerencias);
});


/////////////////////////////////////////////////////////////////////////////////////
/////////////////////////////////////////////////////////////////////////////////////