import { Component, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import Swal from 'sweetalert2';
import { AuthService } from '../../core/services/auth.service';
import { mensajeError } from '../../core/services/mensaje-error';

@Component({
  selector: 'app-registro',
  imports: [RouterLink],
  templateUrl: './registro.html',
})
export class Registro {
  private readonly router = inject(Router);

  private readonly auth = inject(AuthService);

  async registrar(evento: Event): Promise<void> {
    evento.preventDefault();
    const datos = new FormData(evento.target as HTMLFormElement);
    try {
      await this.auth.registrar(
        String(datos.get('nombre')),
        String(datos.get('email')),
        String(datos.get('password')),
      );
    } catch (error) {
      Swal.fire({ icon: 'error', title: 'No se pudo crear la cuenta', text: mensajeError(error) });
      return;
    }

    await Swal.fire({
      icon: 'success',
      title: 'Cuenta creada correctamente',
      text: 'Ya puedes iniciar sesión.',
      confirmButtonText: 'Ir al login',
      confirmButtonColor: '#1f4e49',
    });

    this.router.navigateByUrl('/login');
  }
}