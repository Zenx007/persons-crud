import { Pipe, PipeTransform } from '@angular/core';

import { formatCpf } from '../utils/cpf';

@Pipe({ name: 'cpf' })
export class CpfPipe implements PipeTransform {
  transform(value: string | null | undefined): string {
    return formatCpf(value);
  }
}
