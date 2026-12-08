import { Component, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Layout } from '../../components/layout/layout';
import { EduTrackDataService, LlaveMaestra } from '../../services/edutrack-data.service';
import { mensajeDeError } from '../../utils/errores';

@Component({
  selector: 'app-llaves-maestras',
  imports: [Layout, FormsModule],
  templateUrl: './llaves-maestras.html',
})
export class LlavesMaestras implements OnInit {
  readonly llaves = signal<LlaveMaestra[]>([]);
  readonly error = signal<string | null>(null);
  readonly aviso = signal<string | null>(null);
  readonly cargando = signal(false);
  readonly editando = signal<number | null>(null);
  nombre = '';
  uid = '';
  estado: 'activo' | 'inactivo' = 'activo';
  buscar = '';

  constructor(private readonly api: EduTrackDataService) {}

  ngOnInit(): void { this.cargar(); }

  cargar(): void {
    this.cargando.set(true);
    this.api.llavesMaestras().subscribe({
      next: (items) => { this.llaves.set(items); this.cargando.set(false); },
      error: (e) => { this.error.set(mensajeDeError(e)); this.cargando.set(false); },
    });
  }

  get visibles(): LlaveMaestra[] {
    const q = this.buscar.trim().toUpperCase();
    return this.llaves().filter((llave) => !q || `${llave.nombre} ${llave.uid} ${llave.estado}`.toUpperCase().includes(q));
  }

  guardar(): void {
    this.error.set(null); this.aviso.set(null); this.cargando.set(true);
    const datos = { nombre: this.nombre.trim(), uid_tarjeta: this.uid.trim().toUpperCase(), estado: this.estado };
    const solicitud = this.editando() === null
      ? this.api.crearLlaveMaestra(datos)
      : this.api.actualizarLlaveMaestra(this.editando()!, datos);
    solicitud.subscribe({
      next: () => { this.aviso.set('Llave maestra guardada.'); this.limpiar(); this.cargar(); },
      error: (e) => { this.error.set(mensajeDeError(e)); this.cargando.set(false); },
    });
  }

  editar(llave: LlaveMaestra): void {
    this.editando.set(llave.id); this.nombre = llave.nombre; this.uid = llave.uid; this.estado = llave.estado;
  }

  limpiar(): void { this.editando.set(null); this.nombre = ''; this.uid = ''; this.estado = 'activo'; this.cargando.set(false); }
}
