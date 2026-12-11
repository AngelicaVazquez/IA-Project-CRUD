import { HttpClient, HttpParams } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { firstValueFrom } from 'rxjs';

const CLAVE = 'nido_token';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);

  async registrar(nombre: string, email: string, password: string): Promise<void> {
    await firstValueFrom(this.http.post('/api/auth/registro', { nombre, email, password }));
  }

  async entrar(email: string, password: string): Promise<void> {
    // El backend espera un formulario OAuth2, no JSON.
    const cuerpo = new HttpParams().set('username', email).set('password', password);
    const respuesta = await firstValueFrom(
      this.http.post<{ access_token: string }>('/api/auth/token', cuerpo),
    );
    sessionStorage.setItem(CLAVE, respuesta.access_token);
  }

  /** true si hay un token y no ha caducado. */
  haySesion(): boolean {
    const token = sessionStorage.getItem(CLAVE);
    if (!token) return false;
    try {
      const datos = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
      return datos.exp * 1000 > Date.now();
    } catch {
      return false;
    }
  }

  /** Cierra la sesión: avisa al backend y borra el token del navegador. */
  async salir(): Promise<void> {
    const token = sessionStorage.getItem(CLAVE);
    sessionStorage.removeItem(CLAVE); // primero lo borramos: la sesión se cierra pase lo que pase
    if (!token) return;

    try {
      await firstValueFrom(
        this.http.post('/api/auth/logout', null, {
          headers: { Authorization: `Bearer ${token}` },
        }),
      );
    } catch {
      // Si el servidor no responde (o aún no tiene logout), la sesión local ya está cerrada.
    }
  }
}

export const conSesion: CanActivateFn = () =>
  inject(AuthService).haySesion() || inject(Router).parseUrl('/login');
