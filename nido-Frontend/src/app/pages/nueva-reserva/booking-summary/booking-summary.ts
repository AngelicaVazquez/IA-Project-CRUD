import { Component, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { ReservaBorradorStore } from '../../../core/services/reserva-borrador.store';
import { mensajeError } from '../../../core/services/mensaje-error';
import Swal from 'sweetalert2';

/**
 * Resumen de la reserva (columna derecha de la pantalla).
 *
 * Muestra en un vistazo lo que el usuario ha elegido en schedule-form y
 * room-picker, contiene el botón de confirmar y, tras una confirmación
 * correcta, un mensaje de éxito con enlace a "Mis reservas".
 *
 * Es la única pieza de la pantalla que "cierra" el flujo: llama a
 * store.confirmar(), que internamente decide entre crear una reserva nueva
 * o actualizar la que se está editando (según editandoId). El resto de
 * piezas se limitan a leer o escribir en el store.
 *
 * No recibe inputs ni emite outputs: comparte el store con las otras dos.
 */
@Component({
  selector: 'app-booking-summary',
  imports: [RouterLink],
  templateUrl: './booking-summary.html',
  styleUrl: './booking-summary.css',
})
export class BookingSummary {
  /** Store compartido de la reserva en curso. `protected` para la plantilla. */
  protected readonly store = inject(ReservaBorradorStore);
  private readonly router = inject(Router);
  /**
   * Bandera local de "confirmación reciente".
   *
   * No vive en el store porque no es estado de la reserva, sino de esta
   * pantalla: sirve para mostrar el mensaje de éxito después de pulsar el
   * botón. Se pone a true al confirmar y se quedaría así hasta que el
   * componente se destruya o se pulse de nuevo el botón.
   */
  protected readonly confirmada = signal(false);

  // --- Textos derivados para la plantilla ---------------------------------

  /**
   * Fecha en formato largo español ("vie, 27 de noviembre") o "—" si no hay.
   *
   * Detalle clave: se añade "T00:00:00" al string ISO antes de construir el
   * Date para que se interprete en hora LOCAL. Si se pasara solo
   * "2026-11-27", JavaScript lo trataría como UTC y, según la zona horaria
   * del usuario, podría mostrarse el día anterior.
   *
   * El "—" cubre el caso de fecha vacía (por ejemplo, mientras el <input
   * type="date"> está a medio rellenar): en vez de un texto roto, la
   * plantilla pinta un guion.
   */
  protected readonly fechaTexto = computed(() => {
    const fecha = this.store.fecha();
    if (!fecha) return '—';
    return new Date(`${fecha}T00:00:00`).toLocaleDateString('es-ES', {
      weekday: 'short',
      day: 'numeric',
      month: 'long',
    });
  });

  /**
   * Horario en formato "10:00 – 12:00" o "—" si falta alguna franja.
   *
   * Lee los computed franjaInicio y franjaFin del store, que ya traducen
   * los ids a objetos FranjaHoraria. Se exige que existan AMBOS para pintar
   * el texto: si solo uno estuviera disponible, mostrar "10:00 – —" sería
   * más confuso que un "—" limpio.
   */
  protected readonly horario = computed(() => {
    const inicio = this.store.franjaInicio();
    const fin = this.store.franjaFin();
    return inicio && fin ? `${inicio.horaInicio} – ${fin.horaFin}` : '—';
  });

  // --- Acción principal ----------------------------------------------------

  /**
   * Confirma el borrador a través del store y marca la pantalla como
   * "confirmada" si la operación ha ido bien.
   *
   * store.confirmar() devuelve la Reserva resultante o null si no había una
   * sala válida seleccionada (el botón está deshabilitado con
   * puedeConfirmar(), pero el store también se protege por si acaso). Solo
   * marcamos confirmada=true cuando ha habido reserva: así nunca se muestra
   * el mensaje de éxito si por algún motivo la operación no se completó.
   */
  protected async confirmar(): Promise<void> {
    const sala = this.store.salaSeleccionada()?.nombre;
    const editando = this.store.editandoId() !== null;
    const detalle = `${sala} · ${this.fechaTexto()} · ${this.horario()}`;

    // 1. Alerta centrada que pide confirmación (distinta al crear y al editar).
    const respuesta = await Swal.fire({
      icon: 'question',
      title: editando ? '¿Guardar los cambios?' : '¿Confirmar la reserva?',
      text: detalle,
      showCancelButton: true,
      confirmButtonText: editando ? 'Sí, guardar' : 'Sí, reservar',
      cancelButtonText: 'Volver',
      confirmButtonColor: '#1f4e49',
      reverseButtons: true,
    });

    if (!respuesta.isConfirmed) return;

    // 2. Se crea o se actualiza la reserva (el store decide cuál de las dos).
    let reserva;
    try {
      reserva = await this.store.confirmar();
    } catch (error) {
      Swal.fire({
        icon: 'error',
        title: 'No se pudo guardar la reserva',
        text: mensajeError(error),
        confirmButtonText: 'Entendido',
        confirmButtonColor: '#1f4e49',
      });
      return;
    }

    if (!reserva) {
      Swal.fire({
        icon: 'error',
        title: 'No se pudo guardar la reserva',
        text: 'Elige una sala libre para ese horario.',
        confirmButtonText: 'Entendido',
        confirmButtonColor: '#1f4e49',
      });
      return;
    }

    this.confirmada.set(true);

    // 3. Aviso pequeño abajo a la derecha, que se cierra solo.
    Swal.fire({
      toast: true,
      position: 'bottom-end',
      icon: 'success',
      title: editando ? 'Reserva actualizada' : 'Reserva creada',
      text: detalle,
      showConfirmButton: false,
      timer: 3500,
      timerProgressBar: true,
    });

    // 4. Al editar, se vuelve a "Mis reservas" para ver el resultado.   <-- NUEVO
    if (editando) {                                                      // <-- NUEVO
      this.router.navigateByUrl('/mis-reservas');                        // <-- NUEVO
    }     
  }
}