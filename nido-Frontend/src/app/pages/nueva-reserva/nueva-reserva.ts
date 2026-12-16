import { Component, inject } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { ReservaBorradorStore } from '../../core/services/reserva-borrador.store';
import { ReservasService } from '../../core/services/reservas.service';
import { PageHeader } from '../../shared/ui/page-header/page-header';
import { BookingSummary } from './booking-summary/booking-summary';
import { RoomPicker } from './room-picker/room-picker';
import { ScheduleForm } from './schedule-form/schedule-form';

/**
 * Pantalla principal de reserva.
 *
 * Sirve para dos flujos usando el mismo componente:
 *   - /nueva-reserva:       crea una reserva desde cero (el store se reinicia).
 *   - /editar-reserva/:id:  edita una reserva existente (el store se carga
 *                           con los datos de esa reserva).
 *
 * No tiene lógica propia: solo prepara el ReservaBorradorStore según la ruta
 * y delega el resto en tres piezas que comparten ese mismo store:
 *   - schedule-form:   fecha y horario.
 *   - room-picker:     sala.
 *   - booking-summary: resumen y botón de confirmar.
 * Como los tres leen y escriben en el store, no hace falta pasar datos entre
 * ellos por input/output: la coordinación ya está resuelta en el store.
 */
@Component({
  selector: 'app-nueva-reserva',
  imports: [PageHeader, ScheduleForm, RoomPicker, BookingSummary],
  templateUrl: './nueva-reserva.html',
  styleUrl: './nueva-reserva.css',
})
export class NuevaReserva {
  // --- Dependencias --------------------------------------------------------
  // Todas se declaran como campos para que la lectura sea de arriba abajo:
  // primero las dependencias, luego el arranque.

  private readonly reservasService = inject(ReservasService);
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);

  /**
   * Store compartido por las tres piezas de la pantalla. Lo dejamos
   * `protected` porque la plantilla lo lee directamente.
   */
  protected readonly store = inject(ReservaBorradorStore);

  // --- Arranque ------------------------------------------------------------

  /**
   * Al entrar en la pantalla, decide entre "nueva reserva" y "editar".
   *
   * Se lee el id de la ruta (solo existe en /editar-reserva/:id) usando el
   * snapshot de ActivatedRoute. Aquí es suficiente porque cambiar de una
   * reserva a otra desde esta misma pantalla implicaría navegar a una ruta
   * distinta y Angular destruiría y recrearía el componente; no hay ningún
   * enlace dentro de /editar-reserva que lleve a otra /editar-reserva, así
   * que no necesitamos reaccionar a cambios posteriores del parámetro.
   * (Si en el futuro se añade ese caso, habría que pasar a leer el
   * paramMap como observable o usar withComponentInputBinding.)
   *
   * Nota sobre Number(...): Number(null) y Number(undefined) devuelven
   * 0 y NaN respectivamente, y ambos son falsy. Por eso "!id" cubre a la
   * vez el caso "no hay parámetro" (/nueva-reserva) y el caso "parámetro no
   * numérico". Como los ids reales de reserva empiezan en 1, 0 nunca es un
   * id válido y la comprobación es segura.
   */
  constructor() {
    const id = Number(this.route.snapshot.paramMap.get('id'));

    // Sin id: nueva reserva. Se reinicia el store para no arrastrar los
    // valores de la visita anterior.
    if (!id) {
      this.store.reiniciar();
      return;
    }

    // Con id: modo edición. Se carga la reserva en el store. Si no existe
    // (por ejemplo, un enlace antiguo o un id inventado), se redirige a
    // "Mis reservas" en lugar de mostrar una pantalla vacía o rota.
    this.reservasService
      .cargar()
      .catch(() => undefined)
      .then(() => {
        const reserva = this.reservasService.porId(id);
        if (reserva) {
          this.store.cargar(reserva);
        } else {
          this.router.navigateByUrl('/mis-reservas');
        }
      });
  }
}
