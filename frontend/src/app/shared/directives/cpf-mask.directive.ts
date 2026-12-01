import { Directive, inject } from '@angular/core';
import { NgControl } from '@angular/forms';

import { formatCpf } from '../utils/cpf';

@Directive({
  selector: 'input[appCpfMask]',
  host: {
    inputmode: 'numeric',
    maxlength: '14',
    autocomplete: 'off',
    '(input)': 'onInput($event)',
  },
})
export class CpfMaskDirective {
  private readonly control = inject(NgControl, { self: true });

  protected onInput(event: Event): void {
    const value = (event.target as HTMLInputElement).value;
    const masked = formatCpf(value);
    if (masked !== value) {
      this.control.control?.setValue(masked);
    }
  }
}
