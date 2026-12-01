import { HttpErrorResponse } from '@angular/common/http';

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly details: Record<string, unknown> | null = null,
  ) {
    super(message);
    this.name = 'ApiError';
  }

  get fieldErrors(): Record<string, string> {
    if (this.status !== 422 || !this.details) return {};
    return Object.fromEntries(
      Object.entries(this.details).filter(([, value]) => typeof value === 'string'),
    ) as Record<string, string>;
  }

  static from(error: HttpErrorResponse): ApiError {
    if (error.status === 0) {
      return new ApiError(0, 'network_error', 'Não foi possível conectar ao servidor.');
    }
    const body = error.error;
    if (body && typeof body === 'object' && 'message' in body) {
      return new ApiError(error.status, body.code ?? 'error', body.message, body.details ?? null);
    }
    return new ApiError(error.status, 'unexpected_error', 'Erro inesperado no servidor.');
  }
}
