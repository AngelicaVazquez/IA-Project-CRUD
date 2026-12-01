import { Injectable, signal } from '@angular/core';
import { SALAS_MOCK } from '../mock/datos-mock';
import { Sala } from '../models/sala';

/**
 * Catálogo de salas del coworking.
 *
 * Solo expone la lista de salas; no tiene lógica de reservas. Quien decide
 * cuáles están libres es ReservasService.salaLibre(), y quien las filtra
 * según la fecha y el horario es ReservaBorradorStore.salasDisponibles.
 *
 * Es un singleton (providedIn: 'root'): toda la app comparte la misma
 * instancia y, por tanto, la misma lista de salas.
 */
@Injectable({ providedIn: 'root' })
export class SalasService {
  /**
   * Lista completa de salas, de solo lectura para el resto de la app.
   *
   * Se inicializa con las salas de ejemplo (SALAS_MOCK) y se expone con
   * asReadonly() para que ningún componente pueda hacer .set() o .update()
   * sobre ella: las salas son datos fijos del catálogo, no estado de la UI.
   * Modificarlas sería cosa del backend (crear, renombrar o borrar salas),
   * no de la pantalla de reservas.
   *
   * Cuando exista backend, este signal se rellenará con la respuesta de la
   * API sin que cambie la firma del servicio.
   */
  readonly salas = signal<Sala[]>(SALAS_MOCK).asReadonly();
}