import { DecimalPipe } from '@angular/common';
import { ChangeDetectionStrategy, Component, computed, input, output } from '@angular/core';

import { Page } from '../../../../shared/models/page.model';
import { CpfPipe } from '../../../../shared/pipes/cpf.pipe';
import { ageFrom, initials } from '../../data-access/person-display';
import { Person, PersonSummary, Sex } from '../../data-access/person.model';

interface SexOption {
  value: Sex | '';
  label: string;
  count: number;
}

@Component({
  selector: 'app-person-list',
  imports: [CpfPipe, DecimalPipe],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './person-list.html',
  styleUrl: './person-list.scss',
})
export class PersonList {
  readonly page = input<Page<Person> | null>(null);
  readonly summary = input<PersonSummary | null>(null);
  readonly selectedId = input<number | null>(null);
  readonly query = input('');
  readonly sex = input<Sex | ''>('');
  readonly loading = input(false);

  readonly queryChange = output<string>();
  readonly searched = output<void>();
  readonly sexChange = output<Sex | ''>();
  readonly selected = output<Person>();
  readonly pageChange = output<number>();

  protected readonly options = computed<SexOption[]>(() => {
    const summary = this.summary();
    return [
      { value: '', label: 'Todos', count: summary?.total ?? 0 },
      { value: 'M', label: 'Masculino', count: summary?.male ?? 0 },
      { value: 'F', label: 'Feminino', count: summary?.female ?? 0 },
    ];
  });

  protected readonly initials = initials;
  protected readonly ageFrom = ageFrom;

  protected onQuery(event: Event): void {
    this.queryChange.emit((event.target as HTMLInputElement).value);
  }
}
