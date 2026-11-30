import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';

/**
 * Nombre lógico de cada icono del menú.
 *
 * Es un union de literales para que TypeScript avise si escribimos un nombre
 * que la plantilla no sabe dibujar (el @switch de sidebar.html solo contempla
 * estos tres casos).
 */
type NombreIcono = 'calendario' | 'mas' | 'cancelar';

/** Un botón del menú lateral: a dónde lleva, qué texto muestra y qué icono usa. */
interface EnlaceSidebar {
  ruta: string;
  texto: string;
  icono: NombreIcono;
}

/**
 * Menú lateral fijo de la aplicación.
 *
 * Solo aporta los datos de navegación; la pintura (logotipo, botones con
 * icono SVG, estados hover/activo/foco y la franja compacta en pantallas
 * pequeñas) vive en sidebar.html y sidebar.css.
 *
 * RouterLink navega sin recargar la página y RouterLinkActive añade la clase
 * "activo" al botón cuya ruta coincide con la URL actual.
 */
@Component({
  selector: 'app-sidebar',
  imports: [RouterLink, RouterLinkActive],
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.css',
})
export class Sidebar {
  /**
   * Definición de los tres botones del menú, en el orden en que se muestran.
   *
   * Es `protected` (no `private`) porque la plantilla lo recorre con @for;
   * y `readonly` porque la lista no cambia en tiempo de ejecución.
   */
  protected readonly enlaces: readonly EnlaceSidebar[] = [
    { ruta: '/mis-reservas',    texto: 'Mis reservas',    icono: 'calendario' },
    { ruta: '/nueva-reserva',   texto: 'Nueva reserva',   icono: 'mas' },
    { ruta: '/cancelar-reserva', texto: 'Cancelar reserva', icono: 'cancelar' },
  ];
}