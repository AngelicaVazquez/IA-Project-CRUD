import { Component, inject } from '@angular/core';
import { ReservaBorradorStore } from '../../../core/services/reserva-borrador.store';

/**
 * Selector de sala (paso 2 de la reserva).
 *
 * Componente "de paso": no tiene estado propio ni métodos. Solo inyecta el
 * ReservaBorradorStore para que la plantilla lo lea y escriba directamente
 * (salasDisponibles(), salaId(), salaId.set(...)).
 *
 * Deliberadamente NO añade lógica aquí:
 *   - Qué salas están libres         → store.salasDisponibles()
 *   - Cuál está seleccionada         → store.salaId()
 *   - Cuándo mostrar el mensaje vacío → store.fechaValida() + @empty en HTML
 *   - Cómo se selecciona una sala     → store.salaId.set(id) desde el (click)
 *
 * Si en el futuro hay que añadir una regla (por ejemplo, impedir reservar
 * salas de más de X personas, o registrar analítica al elegir), el sitio
 * correcto es el store si afecta al estado compartido, o un método nuevo
 * aquí si es puramente de esta pantalla. Lo que no toca es duplicar en el
 * componente reglas que ya están en el store.
 *
 * Como el resto de piezas de esta pantalla (schedule-form, booking-summary),
 * no se comunica con ellas por inputs/outputs: comparten el mismo store.
 */
@Component({
  selector: 'app-room-picker',
  templateUrl: './room-picker.html',
  styleUrl: './room-picker.css',
})
export class RoomPicker {
  /**
   * Store compartido de la reserva en curso. `protected` porque la plantilla
   * lo lee y escribe directamente: no hay métodos intermedios que oculten
   * los signals.
   */
  protected readonly store = inject(ReservaBorradorStore);
}