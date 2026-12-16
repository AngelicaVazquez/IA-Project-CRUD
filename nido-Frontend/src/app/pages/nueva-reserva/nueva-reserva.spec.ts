import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { signal } from '@angular/core';
import { ReservasService } from '../../core/services/reservas.service';
import { NuevaReserva } from './nueva-reserva';

describe('NuevaReserva', () => {
  let component: NuevaReserva;
  let fixture: ComponentFixture<NuevaReserva>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NuevaReserva],
      providers: [
        provideRouter([]),
        { provide: ReservasService, useValue: { reservas: signal([]), cargar: () => Promise.resolve([]), salaLibre: () => true, crear: () => Promise.resolve(null), actualizar: () => Promise.resolve(null) } },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(NuevaReserva);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => expect(component).toBeTruthy());
});
