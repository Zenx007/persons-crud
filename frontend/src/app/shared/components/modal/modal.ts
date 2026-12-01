import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  effect,
  input,
  output,
  viewChild,
} from '@angular/core';

@Component({
  selector: 'app-modal',
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <dialog #dialog class="modal" [class.modal--dark]="variant() === 'dark'" [attr.aria-labelledby]="titleId" (close)="closed.emit()">
      <header class="modal__header">
        <h2 [id]="titleId">{{ title() }}</h2>
        <button type="button" class="modal__close" aria-label="Fechar" (click)="dialog.close()">
          ×
        </button>
      </header>
      <div class="modal__body"><ng-content /></div>
      <footer class="modal__footer"><ng-content select="[modal-actions]" /></footer>
    </dialog>
  `,
  styles: `
    .modal {
      width: min(440px, calc(100vw - 2rem));
      padding: 0;
      border: 0;
      border-radius: var(--radius-lg);
      background: var(--color-surface);
      color: var(--color-text);
      box-shadow: var(--shadow-lg);
    }
    .modal::backdrop {
      background: rgb(23 23 23 / 0.4);
      backdrop-filter: blur(2px);
    }
    .modal[open] { animation: pop 0.15s ease-out; }
    .modal__header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 1rem 1.25rem 0;
    }
    h2 { margin: 0; font-size: 1.0625rem; }
    .modal__close {
      background: none;
      border: 0;
      font-size: 1.5rem;
      line-height: 1;
      color: var(--color-muted);
      cursor: pointer;
    }
    .modal__body { padding: 1rem 1.25rem; }
    .modal__footer {
      display: flex;
      justify-content: flex-end;
      gap: 0.5rem;
      padding: 0 1.25rem 1.25rem;
    }
    .modal--dark {
      background: var(--color-ink);
      color: #fff;
    }
    .modal--dark .modal__close { color: rgb(255 255 255 / 0.7); }
    .modal--dark .modal__close:hover { color: #fff; }
    @keyframes pop { from { transform: scale(0.96); opacity: 0; } }
  `,
})
export class Modal {
  private static nextId = 0;

  readonly title = input.required<string>();
  readonly open = input(false);
  readonly variant = input<'light' | 'dark'>('light');
  readonly closed = output<void>();

  protected readonly titleId = `modal-title-${Modal.nextId++}`;
  private readonly dialog = viewChild.required<ElementRef<HTMLDialogElement>>('dialog');

  constructor() {
    effect(() => {
      const el = this.dialog().nativeElement;
      if (this.open() && !el.open) el.showModal();
      if (!this.open() && el.open) el.close();
    });
  }
}
