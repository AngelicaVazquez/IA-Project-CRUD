import { Component, computed, inject, input, output } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Reserva } from '../../../core/models/reserva';
import { FranjasService } from '../../../core/services/franjas.service';
import { SalasService } from '../../../core/services/salas.service';

/**
 * Lista de tarjetas de reservas, compartida por "Mis reservas" y
 * "Cancelar reserva".
 *
 * Es un componente de presentación: recibe las reservas por input y, cuando
 * el usuario pulsa "Cancelar" en una tarjeta, avisa al padre con el output
 * (cancelar). No modifica datos por su cuenta ni pide confirmación: el padre
 * es quien muestra la alerta de confirmación y llama a
 * ReservasService.cancelar(id).
 *
 * Los inputs cancelable y editable son independientes:
 *   - cancelable → muestra el botón "Cancelar".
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

  /** Si es true, cada tarjeta muestra el botón "Cancelar". */
  readonly cancelable = input(false);

  /** Si es true, cada tarjeta muestra el botón "Editar". */
  readonly editable = input(false);

  /**
   * Emite la reserva que el usuario quiere cancelar: su id y un texto con el
   * detalle ("Sala 1 · viernes, 27 de noviembre · 10:00 – 11:00") para que el
   * padre pueda mostrarlo en la alerta de confirmación.
   */
  readonly cancelar = output<{ id: number; detalle: string }>();

  // --- Dependencias --------------------------------------------------------
  // Solo para traducir ids a nombres/horas legibles; no se modifican datos.

  private readonly salasService = inject(SalasService);
  private readonly franjasService = inject(FranjasService);

  // --- Datos listos para la plantilla --------------------------------------

  /**
   * Convierte las reservas recibidas en filas listas para pintar:
   * nombre de sala, fecha larga en español, horario "10:00 – 12:00",
   * duración legible ("1 hora" / "2 horas") y un texto de detalle que reúne
   * sala, fecha y horario para la alerta de cancelación.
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

        const nombreSala = sala?.nombre ?? 'Sala desconocida';
        const fecha = new Date(`${r.fecha}T00:00:00`).toLocaleDateString('es-ES', {
          weekday: 'long',
          day: 'numeric',
          month: 'long',
        });
        const horario = inicio && fin ? `${inicio.horaInicio} – ${fin.horaFin}` : '—';

        return {
          id: r.id,
          sala: nombreSala,
          fecha,
          horario,
          duracion: `${horas} ${horas === 1 ? 'hora' : 'horas'}`,
          detalle: `${nombreSala} · ${fecha} · ${horario}`,
        };
      }),
  );
}