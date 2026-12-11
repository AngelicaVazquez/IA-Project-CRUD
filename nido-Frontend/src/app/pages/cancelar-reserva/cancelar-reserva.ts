import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import Swal from 'sweetalert2';
import { mensajeError } from '../../core/services/mensaje-error';
import { ReservasService } from '../../core/services/reservas.service';
import { BookingList } from '../../shared/ui/booking-list/booking-list';
import { PageHeader } from '../../shared/ui/page-header/page-header';

@Component({
  selector: 'app-cancelar-reserva',
  imports: [PageHeader, BookingList, RouterLink],
  templateUrl: './cancelar-reserva.html',
  styleUrl: './cancelar-reserva.css',
})
export class CancelarReserva {
  private readonly reservasService = inject(ReservasService);

  protected readonly reservas = this.reservasService.reservas;

  protected async cancelar(reserva: { id: number; detalle: string }): Promise<void> {
    // 1. Alerta centrada que bloquea la página hasta responder.
    const respuesta = await Swal.fire({
      icon: 'warning',
      title: '¿Cancelar esta reserva?',
      text: reserva.detalle,
      showCancelButton: true,
      confirmButtonText: 'Sí, cancelar',
      cancelButtonText: 'No, mantener',
      confirmButtonColor: '#a33b3b',
      reverseButtons: true,
      focusCancel: true,
    });

    if (!respuesta.isConfirmed) return;

    // 2. Se elimina la reserva.
    try {
      await this.reservasService.cancelar(reserva.id);
    } catch (error) {
      Swal.fire({ icon: 'error', title: 'No se pudo cancelar', text: mensajeError(error) });
      return;
    }

    // 3. Aviso pequeño abajo a la derecha, que se cierra solo.
    Swal.fire({
      toast: true,
      position: 'bottom-end',
      icon: 'success',
      title: 'Reserva cancelada',
      text: reserva.detalle,
      showConfirmButton: false,
      timer: 3500,
      timerProgressBar: true,
    });
  }
}