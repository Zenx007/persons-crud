import { formatCpf, isValidCpf, onlyDigits } from './cpf';

describe('cpf utils', () => {
  it('removes everything that is not a digit', () => {
    expect(onlyDigits('529.982.247-25')).toBe('52998224725');
    expect(onlyDigits(null)).toBe('');
  });

  it('validates check digits', () => {
    expect(isValidCpf('529.982.247-25')).toBeTrue();
    expect(isValidCpf('52998224725')).toBeTrue();
    expect(isValidCpf('52998224724')).toBeFalse();
    expect(isValidCpf('111.111.111-11')).toBeFalse();
    expect(isValidCpf('123')).toBeFalse();
  });

  it('applies the mask progressively', () => {
    expect(formatCpf('529')).toBe('529');
    expect(formatCpf('5299')).toBe('529.9');
    expect(formatCpf('5299822')).toBe('529.982.2');
    expect(formatCpf('52998224725')).toBe('529.982.247-25');
    expect(formatCpf('5299822472599')).toBe('529.982.247-25');
  });
});
