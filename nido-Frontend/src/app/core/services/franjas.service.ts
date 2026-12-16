import { Injectable, signal } from '@angular/core';
import { FRANJAS_MOCK } from '../mock/datos-mock';
import { FranjaHoraria } from '../models/franja-horaria';

/**
 * Catálogo de franjas horarias (una por hora, de 08:00 a 20:00).
 *
 * Las reservas guardan ids de franja, no horas; este servicio es el que
 * traduce esos ids a objetos FranjaHoraria con horaInicio y horaFin legibles.
 * Lo usan, por ejemplo, booking-list (para pintar "10:00 – 12:00") y
 * ReservaBorradorStore (para mostrar las horas del resumen).
 *
 * Es un singleton (providedIn: 'root'): toda la app comparte la misma
 * instancia y, por tanto, la misma lista de franjas.
 */
@Injectable({ providedIn: 'root' })
export class FranjasService {
  /**
   * Lista completa de franjas, de solo lectura para el resto de la app.
   *
   * Se inicializa con las franjas de ejemplo (FRANJAS_MOCK) y se expone con
   * asReadonly() para que ningún componente pueda hacer .set() o .update()
   * sobre ella: las franjas son datos fijos del catálogo, no estado de la UI.
   *
   * Cuando exista backend, este signal se rellenará con la respuesta de la
   * API sin que cambie la firma del servicio.
   */
  readonly franjas = signal<FranjaHoraria[]>(FRANJAS_MOCK).asReadonly();

  /**
   * Devuelve la franja con ese id, o undefined si no existe.
   *
   * Se usa sobre todo en la plantilla, para convertir los ids que guarda una
   * Reserva (franjaInicioId, franjaFinId) en las horas que se muestran al
   * usuario. Si el id no existe devuelve undefined, así que quien llame debe
   * contemplar ese caso (por ejemplo, con un @if en la plantilla o un ?. en
   * TypeScript).
   */
  porId(id: number): FranjaHoraria | undefined {
    return this.franjas().find((f) => f.id === id);
  }
}