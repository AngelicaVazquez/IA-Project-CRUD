import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ReservasService } from '../../core/services/reservas.service';
import { BookingList } from '../../shared/ui/booking-list/booking-list';
import { PageHeader } from '../../shared/ui/page-header/page-header';

/**
 * Pantalla "Cancelar reserva".
 *
 * Muestra todas las reservas con el flujo de cancelación en dos pasos de
 * booking-list y llama a ReservasService.cancelar(id) cuando el usuario
 * confirma. Es la pantalla simétrica de "Mis reservas" (que edita), pero
 * aquí la única acción principal es cancelar.
 *
 * No tiene lógica de presentación propia: el trabajo lo hacen page-header
 * y booking-list; este componente solo conecta el output (cancelar) del
 * hijo con el método cancelar(id) del servicio.
 */
@Component({
  selector: 'app-cancelar-reserva',
  imports: [PageHeader, BookingList, RouterLink],
  templateUrl: './cancelar-reserva.html',
  styleUrl: './cancelar-reserva.css',
})
export class CancelarReserva {
  /** Servicio de reservas. Campo privado, coherente con el resto del proyecto. */
  private readonly reservasService = inject(ReservasService);

  /**
   * Lista de reservas para la plantilla.
   *
   * Es directamente el signal de solo lectura del servicio (no una copia),
   * así que al cancelar una reserva la lista se refresca sola: el servicio
   * actualiza su signal interno y este, al ser el mismo, notifica a la
   * plantilla. `protected` porque la plantilla lo lee; `readonly` porque la
   * propiedad no se reasigna.
   */
  protected readonly reservas = this.reservasService.reservas;

  /**
   * Bandera local de "cancelación reciente".
   *
   * No vive en el store ni en el servicio porque no es estado de la reserva,
   * sino de esta pantalla: sirve para mostrar el mensaje "Reserva cancelada
   * correctamente". Se pone a true al cancelar y se queda así hasta que el
   * componente se destruye (al cambiar de pantalla).
   *
   * Si en el futuro se quiere que el mensaje desaparezca al empezar una
   * nueva cancelación (sin salir de la pantalla), basta con ponerlo a false
   * al principio de cancelar(id). Ahora mismo no se hace para no cambiar el
   * comportamiento actual.
   */
  protected readonly cancelada = signal(false);

  /**
   * Cancela la reserva con ese id.
   *
   * Lo llama booking-list a través del output (cancelar), y SOLO cuando el
   * usuario ha confirmado en el paso "¿Cancelar esta reserva? [Sí, cancelar]".
   * Por eso aquí no hace falta pedir confirmación otra vez: el flujo de dos
   * pasos ya lo gestiona el hijo.
   *
   * No se comprueba que la reserva exista antes de llamar al servicio:
   * ReservasService.cancelar(id) ya está escrito para que un id inexistente
   * no rompa nada (filter simplemente no encuentra coincidencia y la lista
   * se queda igual). Añadir aquí un if sería duplicar una defensa que ya
   * está en el servicio.
   *
   * Después de cancelar, se marca cancelada=true para que la plantilla
   * muestre el mensaje de éxito.
   */
  protected cancelar(id: number): void {
    this.reservasService.cancelar(id);
    this.cancelada.set(true);
  }
}