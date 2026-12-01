import { ChangeDetectionStrategy, Component, input } from '@angular/core';
import { ReactiveFormsModule } from '@angular/forms';

import { CpfMaskDirective } from '../../../../shared/directives/cpf-mask.directive';
import { PERSON_LIMITS, PersonFormGroup } from '../../data-access/person-form.factory';

const RANGE_MESSAGES: Partial<Record<keyof PersonFormGroup['controls'], string>> = {
  height: 'A altura deve estar entre 0,50 m e 2,20 m.',
  weight: 'O peso deve estar entre 2,5 kg e 300 kg.',
};

@Component({
  selector: 'app-person-form',
  imports: [ReactiveFormsModule, CpfMaskDirective],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './person-form.html',
  styleUrl: './person-form.scss',
})
export class PersonForm {
  readonly form = input.required<PersonFormGroup>();
  readonly submitted = input(false);

  protected readonly today = new Date().toISOString().slice(0, 10);
  protected readonly limits = PERSON_LIMITS;

  protected errorFor(controlName: keyof PersonFormGroup['controls']): string | null {
    const control = this.form().controls[controlName];
    if (!this.submitted() || control.dirty || !control.errors) return null;

    const e = control.errors;
    if (e['server']) return e['server'];
    if (e['required']) return 'Campo obrigatório.';
    if (e['cpf']) return 'CPF inválido.';
    if (e['nameLetters']) return 'O nome deve ter no mínimo 3 letras.';
    if (e['maxlength']) return `Máximo de ${e['maxlength'].requiredLength} caracteres.`;
    if (e['birthDateMin']) return 'A data deve ser a partir de 01/01/1900.';
    if (e['birthDateFuture']) return 'A data não pode ser futura.';
    if (e['min'] || e['max']) return RANGE_MESSAGES[controlName] ?? 'Valor fora do permitido.';
    return 'Valor inválido.';
  }
}
