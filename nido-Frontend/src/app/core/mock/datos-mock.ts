import { FranjaHoraria } from '../models/franja-horaria';
import { Sala } from '../models/sala';

export const SALAS_MOCK: Sala[] = [
  { id: 1, nombre: 'Roble' },
  { id: 2, nombre: 'Pino' },
  { id: 3, nombre: 'Olivo' },
  { id: 4, nombre: 'Sauce' },
  { id: 5, nombre: 'Cedro' }
];

export const FRANJAS_MOCK: FranjaHoraria[] = [
  { id: 1, horaInicio: '08:00', horaFin: '09:00' },
  { id: 2, horaInicio: '09:00', horaFin: '10:00' },
  { id: 3, horaInicio: '10:00', horaFin: '11:00' },
  { id: 4, horaInicio: '11:00', horaFin: '12:00' },
  { id: 5, horaInicio: '12:00', horaFin: '13:00' },
  { id: 6, horaInicio: '13:00', horaFin: '14:00' },
  { id: 7, horaInicio: '14:00', horaFin: '15:00' },
  { id: 8, horaInicio: '15:00', horaFin: '16:00' },
  { id: 9, horaInicio: '16:00', horaFin: '17:00' },
  { id: 10, horaInicio: '17:00', horaFin: '18:00' },
  { id: 11, horaInicio: '18:00', horaFin: '19:00' },
];
