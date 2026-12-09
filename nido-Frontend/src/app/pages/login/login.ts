import { Component, inject } from '@angular/core';
import { Router, RouterLink } from '@angular/router';

@Component({
  selector: 'app-login',
  imports: [RouterLink],
  templateUrl: './login.html',
})
export class Login {
  private readonly router = inject(Router);

  entrar(evento: Event): void {
    evento.preventDefault();
    this.router.navigateByUrl('/');
  }
}