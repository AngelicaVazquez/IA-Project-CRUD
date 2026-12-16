import { HttpErrorResponse } from '@angular/common/http';

/** Texto legible a partir de un error de la API. */
export function mensajeError(error: unknown): string {
  if (error instanceof HttpErrorResponse) {
    const detalle = error.error?.detail;
    if (typeof detalle === 'string') return detalle;
    if (Array.isArray(detalle)) return 'Revisa los datos (la contraseña necesita 8 caracteres o más).';
  }
  return 'No se pudo conectar con el servidor.';
}
