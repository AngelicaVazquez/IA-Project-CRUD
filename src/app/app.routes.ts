import { Routes } from '@angular/router';
import { AppShell } from './layout/app-shell/app-shell';

/**
 * Rutas de la aplicación.
 *
 * Todas las páginas cuelgan de AppShell (ruta padre vacía), de modo que el
 * sidebar y la barra superior permanecen visibles y solo cambia el contenido
 * central que se dibuja en su <router-outlet />.
 *
 * Cada página se carga con lazy loading (loadComponent): su código se descarga
 * la primera vez que se visita esa URL, no al arrancar la aplicación.
 */
export const routes: Routes = [
  {
    path: '',
    component: AppShell,
    children: [
      // Ruta raíz: no hay portada propia, así que redirigimos a "Nueva reserva".
      { path: '', pathMatch: 'full', redirectTo: 'nueva-reserva' },

      // Página principal: crear una reserva nueva.
      {
        path: 'nueva-reserva',
        loadComponent: () =>
          import('./pages/nueva-reserva/nueva-reserva').then((m) => m.NuevaReserva),
      },

      // Listado de reservas existentes (solo lectura).
      {
        path: 'mis-reservas',
        loadComponent: () =>
          import('./pages/mis-reservas/mis-reservas').then((m) => m.MisReservas),
      },

      // Mismo listado pero con botón de cancelar (confirmación en dos pasos).
      {
        path: 'cancelar-reserva',
        loadComponent: () =>
          import('./pages/cancelar-reserva/cancelar-reserva').then((m) => m.CancelarReserva),
      },

      // Edición de una reserva concreta: reutilizamos el componente de
      // "Nueva reserva" pasándole el id por la URL (parámetro :id).
      // NOTA: la ruta existe en el código pero no aparece en la documentación;
      // confirma si es una funcionalidad planificada o un resto de pruebas.
      {
        path: 'editar-reserva/:id',
        loadComponent: () =>
          import('./pages/nueva-reserva/nueva-reserva').then((m) => m.NuevaReserva),
      },
    ],
  },

  // Cualquier URL desconocida vuelve a la raíz (y de ahí a nueva-reserva).
  { path: '**', redirectTo: '' },
];