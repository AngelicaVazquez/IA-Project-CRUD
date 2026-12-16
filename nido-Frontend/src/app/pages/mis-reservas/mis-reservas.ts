import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ReservasService } from '../../core/services/reservas.service';
import { BookingList } from '../../shared/ui/booking-list/booking-list';
import { PageHeader } from '../../shared/ui/page-header/page-header';

/**
 * Pantalla "Mis reservas".
 *
 * Vista de solo lectura + edición: muestra todas las reservas existentes y,
 * en cada tarjeta, un botón "Editar" que lleva a /editar-reserva/:id.
 *
 * No tiene lógica propia: el trabajo lo hacen dos piezas compartidas
 * (page-header y booking-list) y el estado lo aporta ReservasService.
 * El componente solo los conecta.
 *
 * La cancelación NO vive aquí, sino en su propia pantalla
 * ("Cancelar reserva"), que reutiliza el mismo booking-list con
 * [cancelable]="true". Cada pantalla tiene una única acción principal.
 */
@Component({
  selector: 'app-mis-reservas',
  imports: [PageHeader, BookingList, RouterLink],
  templateUrl: './mis-reservas.html',
  styleUrl: './mis-reservas.css',
})
export class MisReservas {
  /**
   * Servicio de reservas. Se guarda como campo privado (en lugar de hacer
   * inject(ReservasService).reservas en línea) para que quede explícito de
   * dónde sale el signal público y para poder añadir aquí otros métodos del
   * servicio si algún día hacen falta.
   */
  private readonly reservasService = inject(ReservasService);

  /**
   * Lista de reservas, expuesta a la plantilla.
   *
   * Es directamente el signal de solo lectura del servicio (no una copia),
   * así que cualquier cambio que haga ReservasService.crear(),
   * actualizar() o cancelar() se refleja aquí al instante y la lista se
   * redibuja sola. `protected` porque la plantilla lo lee; `readonly`
   * porque la propiedad no se reasigna (aunque el signal sí cambie por
   * dentro).
   */
  protected readonly reservas = this.reservasService.reservas;
}