import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';

import { isValidCpf } from '../utils/cpf';

export function cpfValidator(): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const value = control.value as string | null;
    if (!value) return null;
    return isValidCpf(value) ? null : { cpf: true };
  };
}
