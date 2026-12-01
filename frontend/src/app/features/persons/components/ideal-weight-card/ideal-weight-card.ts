import { DecimalPipe } from '@angular/common';
import { ChangeDetectionStrategy, Component, computed, input } from '@angular/core';

import { IdealWeight, Sex } from '../../data-access/person.model';

const FORMULAS: Record<Sex, { factor: string; offset: string }> = {
  M: { factor: '72,7', offset: '58' },
  F: { factor: '62,1', offset: '44,7' },
};

@Component({
  selector: 'app-ideal-weight-card',
  imports: [DecimalPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './ideal-weight-card.html',
  styleUrl: './ideal-weight-card.scss',
})
export class IdealWeightCard {
  readonly result = input<IdealWeight | null>(null);

  protected readonly view = computed(() => {
    const result = this.result();
    if (!result) return null;

    const difference = Math.round(result.difference * 100) / 100;
    const status = difference === 0 ? 'equal' : difference > 0 ? 'above' : 'below';

    return {
      ...result,
      ...FORMULAS[result.sex],
      sexLabel: result.sex === 'M' ? 'Homens' : 'Mulheres',
      status,
      gap: Math.abs(difference),
    };
  });
}
