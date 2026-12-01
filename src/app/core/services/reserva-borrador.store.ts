import { computed, inject, Injectable, signal } from '@angular/core';
import { Reserva } from '../models/reserva';
import { FranjasService } from './franjas.service';
import { ReservasService } from './reservas.service';
import { SalasService } from './salas.service';

/**
 * Estado compartido de la reserva que el usuario está rellenando (el "borrador").
 *
 * Lo usan tres componentes de la pantalla de nueva reserva / edición:
 *   - schedule-form: escribe fecha, franjaInicioId y franjaFinId.
 *   - room-picker:   lee salasDisponibles y escribe salaId.
 *   - booking-summary: lee los computed y llama a confirmar().
 *
 * Como todos leen y escriben en el mismo store, no hace falta pasarse datos
 * por input/output entre ellos ni coordinarlos desde la página.
 *
 * Además soporta el modo edición: si editandoId no es null, confirmar()
 * actualiza la reserva existente en lugar de crear una nueva. Los datos
 * iniciales (fecha, franjas) se cargan con cargar(reserva); reiniciar()
 * devuelve el store al estado de "nueva reserva".
 *
 * Es un singleton (providedIn: 'root'). Vive mientras viva la app, pero
 * conviene llamar a reiniciar() al entrar o salir de la pantalla para no
 * arrastrar el estado de la visita anterior.
 */
@Injectable({ providedIn: 'root' })
export class ReservaBorradorStore {
  // --- Dependencias -------------------------------------------------------
  // Servicios que el store consulta para calcular salas libres y para
  // persistir el resultado (crear/actualizar reservas).
  private readonly salasService = inject(SalasService);
  private readonly franjasService = inject(FranjasService);
  private readonly reservasService = inject(ReservasService);

  /**
   * Fecha de hoy en formato ISO local (YYYY-MM-DD).
   *
   * El truco del locale 'sv-SE' (Suecia) es que ese locale formatea las
   * fechas como YYYY-MM-DD, es decir, el mismo formato que necesitamos para
   * los <input type="date"> y para comparar strings contra la fecha de una
   * Reserva. Es preferible a toISOString().split('T')[0], que devuelve la
   * fecha en UTC y podría dar el día anterior o siguiente según la zona
   * horaria del usuario.
   */
  readonly hoy = new Date().toLocaleDateString('sv-SE');

  // --- Estado editable ----------------------------------------------------
  // Son los signals que los componentes de la pantalla modifican.

  /** Fecha elegida (YYYY-MM-DD). Por defecto, hoy. */
  readonly fecha = signal(this.hoy);

  /** Franja de inicio (id). Por defecto, la 3, que corresponde a las 10:00. */
  readonly franjaInicioId = signal(3);

  /** Franja de fin (id). Por defecto, la 3, que termina a las 11:00. */
  readonly franjaFinId = signal(3);

  /** Sala elegida (id) o null si todavía no se ha elegido ninguna. */
  readonly salaId = signal<number | null>(null);

  /** Id de la reserva que se está editando, o null si se está creando una nueva. */
  readonly editandoId = signal<number | null>(null);

  // --- Catálogo de franjas ------------------------------------------------
  // Se expone el signal del servicio para que schedule-form pueda dibujar
  // los desplegables "Desde" y "Hasta" sin inyectar FranjasService por su
  // cuenta (así todos los datos del borrador salen del mismo sitio).

  /** Lista completa de franjas horarias (una por hora, de 08:00 a 20:00). */
  readonly franjas = this.franjasService.franjas;

  // --- Valores derivados --------------------------------------------------
  // Estos computed se recalculan solos cuando cambia cualquier signal del
  // que dependen; los componentes solo tienen que leerlos.

  /**
   * Franjas ofrecidas en el desplegable "Hasta": solo las que empiezan en la
   * hora de inicio o después. Así no se puede elegir un fin anterior al inicio.
   */
  readonly franjasFin = computed(() =>
    this.franjas().filter((f) => f.id >= this.franjaInicioId()),
  );

  /** Objeto FranjaHoraria completo de la franja de inicio (para mostrar la hora). */
  readonly franjaInicio = computed(() => this.franjasService.porId(this.franjaInicioId()));

  /** Objeto FranjaHoraria completo de la franja de fin (para mostrar la hora). */
  readonly franjaFin = computed(() => this.franjasService.porId(this.franjaFinId()));

  /**
   * Duración de la reserva en horas.
   *
   * Se calcula como la diferencia entre los ids + 1 porque los ids son
   * consecutivos y una reserva que empieza y termina en la misma franja
   * (inicio == fin) dura 1 hora, no 0.
   */
  readonly duracion = computed(() => this.franjaFinId() - this.franjaInicioId() + 1);

  /** true si la fecha elegida es hoy o posterior; false si es del pasado. */
  readonly fechaValida = computed(() => this.fecha() >= this.hoy);

  /**
   * Salas libres para la fecha y el horario actuales.
   *
   * Se recalcula cada vez que cambia la fecha, alguna de las franjas o el
   * modo edición. Si la fecha no es válida, se devuelve una lista vacía para
   * no ofrecer salas que no se podrían reservar.
   *
   * Al editar, se pasa editandoId como "ignorarId" a salaLibre() para que la
   * propia reserva que estamos editando no cuente como ocupada por sí misma.
   * El '?? undefined' convierte el null del signal (modo creación) en
   * undefined, que es lo que espera el parámetro opcional del servicio.
   */
  readonly salasDisponibles = computed(() => {
    if (!this.fechaValida()) return [];
    return this.salasService
      .salas()
      .filter((s) =>
        this.reservasService.salaLibre(
          s.id,
          this.fecha(),
          this.franjaInicioId(),
          this.franjaFinId(),
          this.editandoId() ?? undefined,
        ),
      );
  });

  /** Si la sala elegida deja de estar libre al cambiar el horario, vuelve a null. */
  readonly salaSeleccionada = computed(
    () => this.salasDisponibles().find((s) => s.id === this.salaId()) ?? null,
  );

  /** true si hay una sala válida seleccionada y, por tanto, se puede confirmar. */
  readonly puedeConfirmar = computed(() => this.salaSeleccionada() !== null);

  // --- Modificadores del borrador ----------------------------------------

  /**
   * Cambia la hora de inicio.
   *
   * Si la hora de fin queda antes que la de inicio (por ejemplo, el usuario
   * tenía 10:00–12:00 y cambia el inicio a las 13:00), se sube el fin a la
   * misma franja que el inicio para mantener un borrador válido.
   */
  setInicio(id: number): void {
    this.franjaInicioId.set(id);
    if (this.franjaFinId() < id) this.franjaFinId.set(id);
  }

  /** Cambia la hora de fin. El desplegable solo ofrece horas válidas. */
  setFin(id: number): void {
    this.franjaFinId.set(id);
  }

  // --- Cargar / reiniciar (modo edición y nueva reserva) -----------------

  /**
   * Rellena el borrador con los datos de una reserva existente para editarla.
   *
   * Deja editandoId con el id de esa reserva; a partir de aquí, confirmar()
   * actualizará en lugar de crear.
   */
  cargar(reserva: Reserva): void {
    this.editandoId.set(reserva.id);
    this.fecha.set(reserva.fecha);
    this.franjaInicioId.set(reserva.franjaInicioId);
    this.franjaFinId.set(reserva.franjaFinId);
    this.salaId.set(reserva.salaId);
  }

  /**
   * Devuelve el borrador a su estado inicial: hoy, 10:00–11:00, sin sala y
   * en modo "nueva reserva" (sin editandoId).
   *
   * Conviene llamarlo al entrar en la pantalla de nueva reserva para no
   * arrastrar los valores de la visita anterior.
   */
  reiniciar(): void {
    this.editandoId.set(null);
    this.fecha.set(this.hoy);
    this.franjaInicioId.set(3);
    this.franjaFinId.set(3);
    this.salaId.set(null);
  }

  // --- Confirmar ---------------------------------------------------------

  /**
   * Aplica el borrador: crea una reserva nueva o actualiza la que se está
   * editando, según editandoId.
   *
   * Devuelve la Reserva resultante, o null si no hay una sala válida
   * seleccionada (el componente que llama debe comprobar esto antes, pero
   * el null sirve como salvaguarda).
   *
   * - En modo creación, además limpia salaId para que la sala recién
   *   reservada no aparezca como seleccionada al volver al formulario.
   * - En modo edición, no se limpia nada: la pantalla navega fuera y el
   *   siguiente reiniciar() (o cargar()) pondrá el store en su sitio.
   */
  confirmar(): Reserva | null {
    const sala = this.salaSeleccionada();
    if (!sala) return null;

    const datos = {
      salaId: sala.id,
      fecha: this.fecha(),
      franjaInicioId: this.franjaInicioId(),
      franjaFinId: this.franjaFinId(),
    };

    const id = this.editandoId();
    if (id !== null) {
      this.reservasService.actualizar(id, datos);
      return { ...datos, id };
    }

    const reserva = this.reservasService.crear(datos);
    this.salaId.set(null);
    return reserva;
  }
}