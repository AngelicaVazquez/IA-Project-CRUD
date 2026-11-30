import { Component, computed, inject, input, output, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Reserva } from '../../../core/models/reserva';
import { FranjasService } from '../../../core/services/franjas.service';
import { SalasService } from '../../../core/services/salas.service';

/**
 * Lista de tarjetas de reservas, compartida por "Mis reservas" y
 * "Cancelar reserva".
 *
 * Es un componente de presentación: recibe las reservas por input y, cuando
 * el usuario confirma una cancelación, avisa al padre con el output
 * (cancelar). No modifica datos por su cuenta; el padre es quien llama a
 * ReservasService.cancelar(id).
 *
 * Los inputs cancelable y editable son independientes:
 *   - cancelable → activa el flujo de cancelación en dos pasos.
 *   - editable   → muestra un enlace "Editar" a /editar-reserva/:id.
 * Se pueden activar por separado o a la vez. Por eso la plantilla tiene dos
 * bloques @if en lugar de uno fusionado.
 */
@Component({
  selector: 'app-booking-list',
  imports: [RouterLink],
  templateUrl: './booking-list.html',
  styleUrl: './booking-list.css',
})
export class BookingList {
  // --- API pública del componente -----------------------------------------

  /** Reservas a mostrar. Obligatorio: sin lista no hay nada que pintar. */
  readonly reservas = input.required<Reserva[]>();

  /** Si es true, cada tarjeta muestra el flujo de cancelación. */
  readonly cancelable = input(false);

  /** Si es true, cada tarjeta muestra el botón "Editar". */
  readonly editable = input(false);

  /** Emite el id de la reserva SOLO cuando el usuario confirma la cancelación. */
  readonly cancelar = output<number>();

  // --- Dependencias --------------------------------------------------------
  // Solo para traducir ids a nombres/horas legibles; no se modifican datos.

  private readonly salasService = inject(SalasService);
  private readonly franjasService = inject(FranjasService);

  // --- Estado interno ------------------------------------------------------

  /**
   * Id de la tarjeta que está pidiendo confirmación de cancelación, o null
   * si ninguna. Al ser un único valor, solo una tarjeta puede estar en modo
   * "¿Cancelar esta reserva?" a la vez, aunque la lista tenga muchas filas.
   */
  protected readonly confirmandoId = signal<number | null>(null);

  // --- Datos listos para la plantilla --------------------------------------

  /**
   * Convierte las reservas recibidas en filas listas para pintar:
   * nombre de sala, fecha larga en español, horario "10:00 – 12:00" y
   * duración legible ("1 hora" / "2 horas").
   *
   * Hace tres cosas:
   *   1. Ordena por fecha y, si empatan, por franja de inicio. El
   *      localeCompare compara las fechas ISO como strings (YYYY-MM-DD se
   *      ordena alfabéticamente igual que cronológicamente); el segundo
   *      criterio (franjaInicioId) desempata reservas del mismo día.
   *   2. Cruza cada reserva con el catálogo de salas y de franjas para
   *      obtener los textos legibles.
   *   3. Aplica valores de respaldo ("Sala desconocida", "—") por si algún
   *      id quedara huérfano; así la plantilla no tiene que defenderse de
   *      undefined.
   *
   * Detalle importante en el new Date(...): se añade "T00:00:00" para
   * construir la fecha en hora LOCAL. Si se pasara solo "2026-11-27",
   * JavaScript la interpretaría como UTC y, según la zona horaria del
   * usuario, podría mostrarse el día anterior.
   *
   * Se usa [...this.reservas()] antes de sort() para no mutar el array del
   * input: sort() ordena in situ y no queremos tocar la lista original.
   */
  protected readonly items = computed(() =>
    [...this.reservas()]
      .sort((a, b) => a.fecha.localeCompare(b.fecha) || a.franjaInicioId - b.franjaInicioId)
      .map((r) => {
        const sala = this.salasService.salas().find((s) => s.id === r.salaId);
        const inicio = this.franjasService.porId(r.franjaInicioId);
        const fin = this.franjasService.porId(r.franjaFinId);
        const horas = r.franjaFinId - r.franjaInicioId + 1;

        return {
          id: r.id,
          sala: sala?.nombre ?? 'Sala desconocida',
          fecha: new Date(`${r.fecha}T00:00:00`).toLocaleDateString('es-ES', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
          }),
          horario: inicio && fin ? `${inicio.horaInicio} – ${fin.horaFin}` : '—',
          duracion: `${horas} ${horas === 1 ? 'hora' : 'horas'}`,
        };
      }),
  );

  // --- Flujo de cancelación en dos pasos -----------------------------------
  // La tarjeta no emite nada al pulsar "Cancelar": primero pide confirmación
  // y solo si el usuario pulsa "Sí, cancelar" se emite el id al padre.

  /** Marca esta tarjeta como "pendiente de confirmación". */
  protected pedirConfirmacion(id: number): void {
    this.confirmandoId.set(id);
  }

  /** El usuario pulsó "No": se sale del modo confirmación sin emitir nada. */
  protected descartar(): void {
    this.confirmandoId.set(null);
  }

  /**
   * El usuario confirmó la cancelación. Se limpia el estado de confirmación
   * y se emite el id al padre; este será quien llame al servicio.
   */
  protected confirmarCancelacion(id: number): void {
    this.confirmandoId.set(null);
    this.cancelar.emit(id);
  }
}