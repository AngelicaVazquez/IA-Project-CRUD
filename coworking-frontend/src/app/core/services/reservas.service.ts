import { Injectable, signal } from '@angular/core';
import { RESERVAS_MOCK } from '../mock/datos-mock';
import { Reserva } from '../models/reserva';

/**
 * Almacén de reservas de la aplicación.
 *
 * Es el servicio más importante del proyecto: guarda la lista de reservas y
 * expone las operaciones para crear, actualizar, cancelar, buscar y comprobar
 * si una sala está libre en un horario concreto.
 *
 * Igual que el resto de servicios, hoy trabaja contra datos en memoria
 * (RESERVAS_MOCK). Cuando exista backend, los métodos cambiarán por llamadas
 * HTTP sin que los componentes tengan que enterarse: la firma pública del
 * servicio seguirá siendo la misma.
 *
 * El estado se guarda en un signal privado (_reservas) y se expone una
 * versión de solo lectura (reservas). Así nadie de fuera puede modificarlo
 * directamente: tiene que pasar por los métodos, que son los que aplican las
 * reglas del negocio.
 *
 * Al actualizar el signal con update(), todos los computed y plantillas que
 * lo leen se refrescan automáticamente (por eso "Mis reservas" y "Cancelar
 * reserva" se actualizan solos).
 */
@Injectable({ providedIn: 'root' })
export class ReservasService {
  /** Estado interno. Solo este servicio puede modificarlo. */
  private readonly _reservas = signal<Reserva[]>(RESERVAS_MOCK);

  /** Vista pública de solo lectura. Es lo que leen los componentes y los computed. */
  readonly reservas = this._reservas.asReadonly();

  // --- Lectura -------------------------------------------------------------

  /** Devuelve la reserva con ese id, o undefined si no existe. Se usa al editar. */
  porId(id: number): Reserva | undefined {
    return this._reservas().find((r) => r.id === id);
  }

  // --- Escritura -----------------------------------------------------------

  /**
   * Añade una reserva nueva a la lista y la devuelve.
   *
   * Recibe los datos sin id (Omit<Reserva, 'id'>) y calcula uno nuevo como
   * "id máximo actual + 1". Con Math.max(0, ...) se cubre el caso de lista
   * vacía: sin el 0, Math.max() de un array vacío devuelve -Infinity y la
   * primera reserva tendría id -Infinity + 1.
   *
   * Nota: en cuanto exista backend, será el servidor quien asigne el id y
   * este cálculo desaparecerá.
   */
  crear(datos: Omit<Reserva, 'id'>): Reserva {
    const id = Math.max(0, ...this._reservas().map((r) => r.id)) + 1;
    const nueva: Reserva = { ...datos, id };
    this._reservas.update((lista) => [...lista, nueva]);
    return nueva;
  }

  /**
   * Sustituye los datos de la reserva con ese id, conservando el id.
   *
   * Se usa al editar. La comparación r.id === id decide qué elemento
   * reemplazar; el resto de la lista se queda igual. No se hace nada si el
   * id no existe (map simplemente no encuentra coincidencia).
   */
  actualizar(id: number, datos: Omit<Reserva, 'id'>): void {
    this._reservas.update((lista) => lista.map((r) => (r.id === id ? { ...datos, id } : r)));
  }

  /** Elimina la reserva con ese id. Si no existe, la lista se queda igual. */
  cancelar(id: number): void {
    this._reservas.update((lista) => lista.filter((r) => r.id !== id));
  }

  // --- Consulta ------------------------------------------------------------

  /**
   * ¿Está libre la sala `salaId` el día `fecha` en el tramo [inicioId, finId]?
   *
   * Devuelve true si NINGUNA otra reserva de esa misma sala y ese mismo día
   * se solapa con el tramo pedido; false si hay al menos una que se solape.
   *
   * Regla de solapamiento:
   *
   *   Dos intervalos [aIni, aFin] y [bIni, bFin] se solapan si
   *   aIni <= bFin  Y  bIni <= aFin.
   *
   * Traducido a este método: la reserva existente r ocupa [r.franjaInicioId,
   * r.franjaFinId] y el tramo pedido es [inicioId, finId]. Hay solape cuando
   * se cumplen LAS DOS condiciones a la vez. Gracias a que los ids de franja
   * son enteros consecutivos en orden cronológico, basta con comparar números:
   * no hace falta convertir a horas ni comparar strings.
   *
   * El parámetro opcional `ignorarId` excluye una reserva de la comprobación.
   * Es imprescindible al editar: si estuviéramos editando la reserva 5,
   * querríamos comprobar que la sala está libre "aparte de la 5", porque la 5
   * es precisamente la que vamos a modificar. Sin esto, la reserva se
   * consideraría ocupada por sí misma y no habría forma de guardar cambios
   * que mantuvieran la misma sala y el mismo horario.
   */
  salaLibre(
    salaId: number,
    fecha: string,
    inicioId: number,
    finId: number,
    ignorarId?: number,
  ): boolean {
    return !this._reservas().some(
      (r) =>
        r.id !== ignorarId &&
        r.salaId === salaId &&
        r.fecha === fecha &&
        r.franjaInicioId <= finId &&
        inicioId <= r.franjaFinId,
    );
  }
}