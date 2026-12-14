import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { NavigationEnd, Router } from '@angular/router';
import { filter, firstValueFrom, map, startWith } from 'rxjs';
import { AuthService } from '../../core/services/auth.service';

/**
 * Títulos de la barra superior, emparejados con el prefijo de su URL.
 *
 * Se busca por prefijo (startsWith) y no por igualdad exacta para que rutas
 * con parámetros al final también encuentren su título: /editar-reserva/3
 * empieza por /editar-reserva, así que muestra "Editar reserva".
 *
 * El orden importa: si dos prefijos se solapan, gana el primero de la lista.
 * Aquí no ocurre, pero conviene tenerlo en cuenta si se añaden rutas nuevas.
 */
const TITULOS: [string, string][] = [
  ['/nueva-reserva', 'Nueva reserva'],
  ['/editar-reserva', 'Editar reserva'],
  ['/mis-reservas', 'Mis reservas'],
  ['/cancelar-reserva', 'Cancelar reserva'],
];

/**
 * Barra superior: miga de pan ("Workspace / título de la página") y fecha de hoy.
 *
 * No tiene plantilla compleja; toda la lógica consiste en traducir la URL
 * actual a un título legible y en formatear la fecha en español.
 */
@Component({
  selector: 'app-topbar',
  templateUrl: './topbar.html',
  styleUrl: './topbar.css',
})
export class Topbar {
  private readonly router = inject(Router);
  private readonly auth = inject(AuthService);
  /**
   * Título de la página actual, como signal.
   *
   * Se construye escuchando los eventos del Router y quedándose solo con
   * NavigationEnd (el momento en que la navegación ya ha terminado y
   * router.url es la URL nueva). El resto de eventos del ciclo de navegación
   * (inicio, cancelación, redirecciones intermedias) se descartan con filter.
   *
   * - startWith(null): emite un valor inicial para que el signal exista desde
   *   el primer render, antes de que ocurra ninguna navegación. Va DESPUÉS
   *   del filter a propósito, para que ese null no se filtre como si fuera
   *   un NavigationEnd.
   * - map: convierte el evento en el título. Se quita la query string
   *   (?foo=bar) para que no interfiera con el startsWith y se busca el
   *   primer prefijo que coincida. Si ninguno coincide, cadena vacía (la
   *   ruta comodín redirige, así que en la práctica no debería pasar).
   * - toSignal: convierte el observable en signal para poder leerlo en la
   *   plantilla como titulo() y que se actualice solo al navegar.
   */
  protected readonly titulo = toSignal(
    this.router.events.pipe(
      filter((e) => e instanceof NavigationEnd),
      startWith(null),
      map(() => {
        const url = this.router.url.split('?')[0];
        return TITULOS.find(([ruta]) => url.startsWith(ruta))?.[1] ?? '';
      }),
    ),
    { initialValue: '' },
  );

  /**
   * Fecha de hoy en formato largo español ("viernes, 27 de noviembre de 2026").
   *
   * Se calcula una sola vez al construir el componente. Es correcto porque
   * Topbar vive dentro de AppShell (la ruta padre) y no se destruye al
   * navegar entre páginas; solo se recalcularía si se recargara la app.
   *
   * La primera letra se pone en mayúscula desde el CSS (.fecha::first-letter),
   * no aquí, para no romper el formato nativo de toLocaleDateString.
   */
  protected readonly hoy = new Date().toLocaleDateString('es-ES', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });
  

  protected async salir(): Promise<void> {
  await this.auth.salir();
  this.router.navigateByUrl('/login');
  }
}