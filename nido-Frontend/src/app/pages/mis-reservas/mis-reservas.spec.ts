import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { signal } from '@angular/core';
import { ReservasService } from '../../core/services/reservas.service';
import { MisReservas } from './mis-reservas';

describe('MisReservas', () => {
  let component: MisReservas;
  let fixture: ComponentFixture<MisReservas>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [MisReservas],
      providers: [
        provideRouter([]),
        { provide: ReservasService, useValue: { reservas: signal([]), cargar: () => Promise.resolve([]), salaLibre: () => true } },
      ],
    }).compileComponents();
    fixture = TestBed.createComponent(MisReservas);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => expect(component).toBeTruthy());
});
