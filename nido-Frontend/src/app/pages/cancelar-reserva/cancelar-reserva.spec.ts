import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { signal } from '@angular/core';
import { ReservasService } from '../../core/services/reservas.service';
import { CancelarReserva } from './cancelar-reserva';

describe('CancelarReserva', () => {
  let component: CancelarReserva;
  let fixture: ComponentFixture<CancelarReserva>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [CancelarReserva],
      providers: [
        provideRouter([]),
        { provide: ReservasService, useValue: { reservas: signal([]), cargar: () => Promise.resolve([]), salaLibre: () => true, cancelar: () => Promise.resolve() } },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(CancelarReserva);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => expect(component).toBeTruthy());
});
