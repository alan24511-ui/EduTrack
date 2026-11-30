import { Component, OnDestroy, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Layout } from '../../components/layout/layout';
import { EduTrackDataService, EstadoPermisoSalida, PermisoSalida } from '../../services/edutrack-data.service';
import { mensajeDeError } from '../../utils/errores';

@Component({
  selector: 'app-permisos-salida',
  imports: [Layout, FormsModule],
  templateUrl: './permisos-salida.html',
})
export class PermisosSalida implements OnInit, OnDestroy {
  readonly flujo = signal<EstadoPermisoSalida | null>(null);
  readonly filas = signal<PermisoSalida[]>([]);
  readonly error = signal<string | null>(null);
  readonly cargando = signal(false);
  desde = '';
  hasta = '';
  buscarTexto = '';
  private timer: ReturnType<typeof setInterval> | null = null;
  private ultimaCargaPermiso: number | null = null;

  constructor(private readonly api: EduTrackDataService) {}

  ngOnInit(): void {
    this.actualizarEstado();
    this.buscar();
    this.timer = setInterval(() => this.actualizarEstado(), 800);
  }

  ngOnDestroy(): void { if (this.timer) clearInterval(this.timer); }

  actualizarEstado(): void {
    this.api.estadoPermisoSalida().subscribe({
      next: (estado) => {
        this.flujo.set(estado);
        if (estado.permiso && estado.permiso.id !== this.ultimaCargaPermiso) {
          this.ultimaCargaPermiso = estado.permiso.id;
          this.buscar();
        }
      },
      error: (e) => this.error.set(mensajeDeError(e)),
    });
  }

  iniciar(): void {
    this.error.set(null);
    this.api.iniciarPermisoSalida().subscribe({
      next: (estado) => this.flujo.set(estado),
      error: (e) => this.error.set(mensajeDeError(e)),
    });
  }

  cancelar(): void {
    this.api.cancelarPermisoSalida().subscribe({
      next: (estado) => this.flujo.set(estado),
      error: (e) => this.error.set(mensajeDeError(e)),
    });
  }

  buscar(): void {
    this.cargando.set(true);
    this.api.historialPermisosSalida({ desde: this.desde, hasta: this.hasta, q: this.buscarTexto.trim() }).subscribe({
      next: (rows) => { this.filas.set(rows); this.cargando.set(false); },
      error: (e) => { this.error.set(mensajeDeError(e)); this.cargando.set(false); },
    });
  }

  tituloEstado(): string {
    const estado = this.flujo()?.estado;
    const titulos: Record<string, string> = {
      inactivo: 'Inicia el proceso para activar la lectura RFID',
      esperando_maestra: 'Esperando tarjeta de maestra',
      validando_maestra: 'Identificando maestra',
      esperando_alumno: 'Maestra identificada · esperando tarjeta de alumno',
      registrando: 'Registrando permiso',
      permiso_autorizado: 'Permiso autorizado',
      tarjeta_no_registrada: 'Tarjeta no registrada',
      operacion_cancelada: 'Operación cancelada',
    };
    return estado ? titulos[estado] ?? 'Preparando lector' : 'Conectando con el lector';
  }

  fechaHora(valor: string): string {
    const fecha = new Date(valor);
    return `${fecha.toLocaleDateString('es-MX')} · ${fecha.toLocaleTimeString('es-MX')}`;
  }
}
