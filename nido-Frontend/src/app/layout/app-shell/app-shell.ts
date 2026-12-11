import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import Swal from 'sweetalert2';
import { mensajeError } from '../../core/services/mensaje-error';
import { ReservasService } from '../../core/services/reservas.service';
import { Sidebar } from '../sidebar/sidebar';
import { Topbar } from '../topbar/topbar';

/**
 * Marco fijo de la aplicación.
 *
 * Es el componente que se asigna a la ruta padre vacía en app.routes.ts, de
 * modo que todas las páginas se dibujan dentro de su <router-outlet />. Así el
 * sidebar y la barra superior permanecen montados mientras cambia solo el
 * contenido central (Angular no los destruye al navegar entre rutas hijas).
 *
 * La plantilla monta una rejilla CSS de dos columnas (15.25rem 1fr):
 *   - izquierda: <app-sidebar />
 *   - derecha:   <app-topbar /> arriba y <router-outlet /> debajo,
 *                todo dentro de un <main class="pagina"> con relleno.
 *
 * No tiene lógica propia: solo compone las piezas del layout.
 */
@Component({
  selector: 'app-shell',
  imports: [RouterOutlet, Sidebar, Topbar],
  templateUrl: './app-shell.html',
  styleUrl: './app-shell.css',
})
export class AppShell {
  constructor() {
    inject(ReservasService)
      .cargar()
      .catch((error) =>
        Swal.fire({ icon: 'error', title: 'No se pudieron cargar las reservas', text: mensajeError(error) }),
      );
  }
}