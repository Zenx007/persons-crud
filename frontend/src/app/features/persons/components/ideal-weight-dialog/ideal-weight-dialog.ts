import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

import { Modal } from '../../../../shared/components/modal/modal';
import { IdealWeight } from '../../data-access/person.model';
import { IdealWeightCard } from '../ideal-weight-card/ideal-weight-card';

@Component({
  selector: 'app-ideal-weight-dialog',
  imports: [Modal, IdealWeightCard],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <app-modal
      [title]="'Peso ideal de ' + (result()?.name ?? '')"
      [open]="!!result()"
      variant="dark"
      (closed)="closed.emit()">
      <app-ideal-weight-card class="flat" [result]="result()" />
      <ng-container modal-actions>
        <button type="button" class="btn btn--light" (click)="closed.emit()">Fechar</button>
      </ng-container>
    </app-modal>
  `,
})
export class IdealWeightDialog {
  readonly result = input<IdealWeight | null>(null);
  readonly closed = output<void>();
}
