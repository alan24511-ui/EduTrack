import { Injectable, signal } from '@angular/core';

type Theme = 'light' | 'dark';

@Injectable({ providedIn: 'root' })
export class ThemeService {
  private readonly storageKey = 'asistec-theme';
  readonly theme = signal<Theme>(this.getInitialTheme());

  constructor() { this.apply(this.theme()); }

  toggle(): void {
    const next: Theme = this.theme() === 'dark' ? 'light' : 'dark';
    this.theme.set(next);
    try { localStorage.setItem(this.storageKey, next); } catch { /* Storage can be disabled by the browser. */ }
    this.apply(next);
  }

  private getInitialTheme(): Theme {
    try {
      const saved = localStorage.getItem(this.storageKey);
      if (saved === 'light' || saved === 'dark') return saved;
    } catch { /* Fall back to the operating system preference. */ }
    return typeof matchMedia !== 'undefined' && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  private apply(theme: Theme): void {
    if (typeof document === 'undefined') return;
    document.documentElement.dataset['theme'] = theme;
    document.documentElement.dataset['bsTheme'] = theme;
    document.documentElement.style.colorScheme = theme;
  }
}
