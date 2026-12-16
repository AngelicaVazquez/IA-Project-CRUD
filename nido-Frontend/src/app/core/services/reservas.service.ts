import { HttpClient } from '@angular/common/http';
import { inject, Injectable, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { Reserva } from '../models/reserva';

/** Reserva tal y como la devuelve la API (horas decimales: 10.5 = 10:30). */
interface ReservaApi {
  id: string;
  sala_id: number;
  fecha: string;
  hora_inicio: number;
  hora_fin: number;
  estado: 'confirmed' | 'cancelled' | 'completed';
}

// La franja 1 empieza a las 08:00. Las medias horas ocupan la franja entera.
function desdeApi(r: ReservaApi): Reserva {
  return {
    id: Number(r.id),
    salaId: r.sala_id,
    fecha: r.fecha,
    franjaInicioId: Math.floor(r.hora_inicio) - 7,
    franjaFinId: Math.ceil(r.hora_fin) - 8,
  };
}

function haciaApi(r: Omit<Reserva, 'id'>) {
  return {
    sala_id: r.salaId,
    fecha: r.fecha,
    hora_inicio: r.franjaInicioId + 7,
    hora_fin: r.franjaFinId + 8,
  };
}

/** Reservas guardadas en el backend, con una copia local en un signal. */
@Injectable({ providedIn: 'root' })
export class ReservasService {
  private readonly http = inject(HttpClient);
  private readonly url = '/api/reservas';
  private readonly _reservas = signal<Reserva[]>([]);

  /** Solo reservas confirmadas. */
  readonly reservas = this._reservas.asReadonly();

  async cargar(): Promise<void> {
    const lista = await firstValueFrom(this.http.get<ReservaApi[]>(this.url));
    this._reservas.set(lista.filter((r) => r.estado === 'confirmed').map(desdeApi));
  }

  porId(id: number): Reserva | undefined {
    return this._reservas().find((r) => r.id === id);
  }

  async crear(datos: Omit<Reserva, 'id'>): Promise<Reserva> {
    const nueva = desdeApi(await firstValueFrom(this.http.post<ReservaApi>(this.url, haciaApi(datos))));
    this._reservas.update((lista) => [...lista, nueva]);
    return nueva;
  }

  async actualizar(id: number, datos: Omit<Reserva, 'id'>): Promise<Reserva> {
    const cambiada = desdeApi(
      await firstValueFrom(this.http.patch<ReservaApi>(`${this.url}/${id}`, haciaApi(datos))),
    );
    this._reservas.update((lista) => lista.map((r) => (r.id === id ? cambiada : r)));
    return cambiada;
  }

  async cancelar(id: number): Promise<void> {
    await firstValueFrom(this.http.delete(`${this.url}/${id}`));
    this._reservas.update((lista) => lista.filter((r) => r.id !== id));
  }

  salaLibre(salaId: number, fecha: string, inicioId: number, finId: number, ignorarId?: number): boolean {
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
