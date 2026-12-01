import { Component, input } from '@angular/core';

/**
 * Cabecera reutilizable de página.
 *
 * Componente de presentación puro: recibe tres textos por input y los pinta
 * con la jerarquía etiqueta → título → subtítulo. No tiene lógica propia ni
 * habla con servicios de negocio (regla de shared/ui/), así que puede usarse
 * en cualquier página sin arrastrar dependencias.
 *
 * Los textos opcionales tienen valor por defecto '' y la plantilla los
 * dibuja con @if: si se quedan vacíos, no se renderiza su <p> y el resto de
 * la cabecera no deja huecos.
 */
@Component({
  selector: 'app-page-header',
  templateUrl: './page-header.html',
  styleUrl: './page-header.css',
})
export class PageHeader {
  /**
   * Texto pequeño en mayúsculas sobre el título (por ejemplo, "RESERVAS").
   * Opcional: si no se pasa, se queda en '' y la plantilla no lo dibuja.
   */
  readonly etiqueta = input('');

  /**
   * Título principal de la página (se pinta como <h1>). Obligatorio.
   *
   * input.required<string>() obliga a pasarlo siempre desde el padre: si
   * alguien usa <app-page-header /> sin [titulo], TypeScript da error en
   * compilación. Es la forma de expresar "este input no puede faltar" sin
   * tener que validarlo a mano dentro del componente.
   */
  readonly titulo = input.required<string>();

  /**
   * Línea descriptiva bajo el título. Opcional: si no se pasa, se queda en ''
   * y la plantilla no la dibuja.
   */
  readonly subtitulo = input('');
}