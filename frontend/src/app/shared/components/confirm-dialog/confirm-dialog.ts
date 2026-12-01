import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

import { Modal } from '../modal/modal';

@Component({
  selector: 'app-confirm-dialog',
  imports: [Modal],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <app-modal [title]="title()" [open]="open()" (closed)="cancelled.emit()">
      <p>{{ message() }}</p>
      <ng-container modal-actions>
        <button type="button" class="btn btn--outline" (click)="cancelled.emit()">Cancelar</button>
        <button type="button" class="btn btn--danger" (click)="confirmed.emit()">
          {{ confirmLabel() }}
        </button>
      </ng-container>
    </app-modal>
  `,
  styles: `p { margin: 0; line-height: 1.5; font-size: 0.9375rem; color: var(--color-muted); }`,
})
export class ConfirmDialog {
  readonly open = input(false);
  readonly title = input('Confirmação');
  readonly message = input.required<string>();
  readonly confirmLabel = input('Confirmar');

  readonly confirmed = output<void>();
  readonly cancelled = output<void>();
}
