import { Component, inject } from '@angular/core';
import { ReservaBorradorStore } from '../../../core/services/reserva-borrador.store';

/**
 * Formulario de fecha y horario (paso 1 de la reserva).
 *
 * Es la "capa de eventos" del HTML: no tiene estado propio, solo traduce lo
 * que el usuario hace en los tres controles (fecha, Desde, Hasta) a
 * operaciones sobre el ReservaBorradorStore. Toda la lógica derivada
 * (franjasFin, fechaValida, salasDisponibles, etc.) ya está en el store.
 *
 * El resto de la pantalla (room-picker, booking-summary) no se comunica con
 * este componente por inputs/outputs: los tres leen y escriben en el mismo
 * store, así que basta con actualizarlo aquí para que todo se refresque.
 */
@Component({
  selector: 'app-schedule-form',
  templateUrl: './schedule-form.html',
  styleUrl: './schedule-form.css',
})
export class ScheduleForm {
  /** Store compartido de la reserva en curso. `protected` para el template. */
  protected readonly store = inject(ReservaBorradorStore);

  // --- Manejadores de los tres controles -----------------------------------
  // Reciben el Event crudo del DOM porque en el HTML se usan los eventos
  // nativos ((input) y (change)) en lugar de ngModel. Así no hace falta
  // importar FormsModule: Angular escucha el evento del navegador y aquí se
  // extrae el valor con un cast al tipo concreto del control.

  /**
   * Cambia la fecha elegida.
   *
   * Se escribe directamente en `store.fecha` (no hay método intermedio en el
   * store) porque no requiere ninguna regla adicional: la validación de que
   * no sea anterior a hoy la hace el computed `fechaValida`, no esta función.
   *
   * El cast a HTMLInputElement es seguro porque el handler está enganchado a
   * un <input type="date">, cuyo .value es siempre un string ISO (YYYY-MM-DD)
   * o '' si el usuario borra el campo. El store acepta ambos.
   */
  protected cambiarFecha(event: Event): void {
    this.store.fecha.set((event.target as HTMLInputElement).value);
  }

  /**
   * Cambia la hora de inicio.
   *
   * Se usa store.setInicio(id) y NO store.franjaInicioId.set(id) porque el
   * setter del store aplica una regla: si la franja de fin queda antes que
   * la nueva de inicio, la sube para mantener el borrador válido. Llamar
   * directamente al signal saltaría esa corrección y dejaría un estado
   * inconsistente (fin anterior a inicio).
   *
   * Number(...) convierte el string del <select> (por ejemplo "3") al
   * número que espera el store (franjaInicioId es number).
   */
  protected cambiarInicio(event: Event): void {
    this.store.setInicio(Number((event.target as HTMLSelectElement).value));
  }

  /**
   * Cambia la hora de fin.
   *
   * Aquí store.setFin(id) es un envoltorio de franjaFinId.set(id) sin
   * lógica extra. Se usa el setter (en lugar del signal directo) por
   * simetría con cambiarInicio y para que el HTML no conozca los detalles
   * internos del store: solo llama a métodos públicos.
   */
  protected cambiarFin(event: Event): void {
    this.store.setFin(Number((event.target as HTMLSelectElement).value));
  }
}