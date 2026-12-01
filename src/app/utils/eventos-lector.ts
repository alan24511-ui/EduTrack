import { EventoLector } from '../services/edutrack-data.service';

export function claseEventoLector(resultado: EventoLector['resultado']): string {
  if (resultado === 'ENTRADA_REGISTRADA') return 'alert-success';
  if (resultado === 'SALIDA_REGISTRADA') return 'alert-primary';
  if (resultado === 'LECTURA_DUPLICADA') return 'alert-secondary';
  if (resultado === 'ASISTENCIA_COMPLETA') return 'alert-info';
  return 'alert-danger';
}

export function tituloEventoLector(resultado: EventoLector['resultado']): string {
  const titulos: Record<EventoLector['resultado'], string> = {
    ENTRADA_REGISTRADA: 'Entrada registrada',
    SALIDA_REGISTRADA: 'Salida registrada',
    LECTURA_DUPLICADA: 'Lectura repetida',
    ASISTENCIA_COMPLETA: 'Asistencia del día completa',
    TARJETA_NO_REGISTRADA: 'Tarjeta no registrada',
    TARJETA_DESACTIVADA: 'Tarjeta fuera de vigencia',
    HORARIO_NO_CONFIGURADO: 'No se pudo registrar la asistencia',
    ERROR_PROCESAMIENTO: 'No se pudo procesar la lectura',
  };
  return titulos[resultado];
}

export function ayudaEventoLector(evento: EventoLector): string | null {
  switch (evento.resultado) {
    case 'TARJETA_NO_REGISTRADA':
      return 'Asocia esta tarjeta a un estudiante desde Tarjetas RFID.';
    case 'TARJETA_DESACTIVADA':
      return 'Revisa las fechas de vigencia de la tarjeta en Tarjetas RFID.';
    case 'HORARIO_NO_CONFIGURADO':
      return evento.mensaje.toLocaleLowerCase().includes('grupo asignado')
        ? 'Asigna un grupo al estudiante y vuelve a pasar la tarjeta.'
        : 'Configura en Horarios la entrada para el grupo y el día de hoy; después vuelve a pasar la tarjeta.';
    case 'LECTURA_DUPLICADA':
      return 'Espera unos segundos antes de volver a acercar la tarjeta.';
    case 'ASISTENCIA_COMPLETA':
      return 'La entrada y la salida ya están guardadas para hoy.';
    case 'ERROR_PROCESAMIENTO':
      return 'Verifica que el estudiante y la tarjeta sigan registrados. Si continúa, revisa la conexión con el servidor.';
    default:
      return null;
  }
}
