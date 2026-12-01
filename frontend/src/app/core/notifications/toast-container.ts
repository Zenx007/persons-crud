import { ChangeDetectionStrategy, Component, inject } from '@angular/core';

import { ToastService } from './toast.service';

@Component({
  selector: 'app-toast-container',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <div class="toasts" aria-live="polite">
      @for (toast of toastService.toasts(); track toast.id) {
        <div class="toast" [class]="'toast toast--' + toast.type" role="status">
          <span>{{ toast.message }}</span>
          <button type="button" aria-label="Fechar" (click)="toastService.dismiss(toast.id)">
            ×
          </button>
        </div>
      }
    </div>
  `,
  styles: `
    .toasts {
      position: fixed;
      top: 1rem;
      right: 1rem;
      left: 1rem;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 0.5rem;
      z-index: 1000;
      pointer-events: none;
    }
    .toast {
      pointer-events: auto;
      display: flex;
      align-items: center;
      gap: 0.75rem;
      max-width: 420px;
      padding: 0.75rem 1rem;
      border-radius: var(--radius-md);
      font-size: 0.875rem;
      color: #fff;
      box-shadow: var(--shadow-lg);
      animation: slide-in 0.2s ease-out;
    }
    .toast--success { background: var(--color-ink); }
    .toast--error { background: var(--color-danger); }
    .toast--info { background: var(--color-ink-soft); }
    button {
      background: none;
      border: 0;
      color: inherit;
      font-size: 1.25rem;
      line-height: 1;
      cursor: pointer;
    }
    @keyframes slide-in {
      from { transform: translateY(-8px); opacity: 0; }
    }
  `,
})
export class ToastContainer {
  protected readonly toastService = inject(ToastService);
}
