import { Component, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import Swal from 'sweetalert2';
import { AuthService } from '../../core/services/auth.service';
import { mensajeError } from '../../core/services/mensaje-error';

@Component({
  selector: 'app-login',
  imports: [RouterLink],
  templateUrl: './login.html',
})
export class Login {
  private readonly router = inject(Router);

  private readonly auth = inject(AuthService);

  async entrar(evento: Event): Promise<void> {
    evento.preventDefault();
    const datos = new FormData(evento.target as HTMLFormElement);
    try {
      await this.auth.entrar(String(datos.get('email')), String(datos.get('password')));
      this.router.navigateByUrl('/');
    } catch (error) {
      Swal.fire({ icon: 'error', title: 'No se pudo iniciar sesión', text: mensajeError(error) });
    }
  }
}
