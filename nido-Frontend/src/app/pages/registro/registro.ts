import { Component, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import Swal from 'sweetalert2';

@Component({
  selector: 'app-registro',
  imports: [RouterLink],
  templateUrl: './registro.html',
})
export class Registro {
  private readonly router = inject(Router);

  async registrar(evento: Event): Promise<void> {
    evento.preventDefault();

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