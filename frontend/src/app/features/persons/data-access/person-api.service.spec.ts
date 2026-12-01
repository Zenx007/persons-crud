import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';

import { ApiError } from '../../../core/http/api-error';
import { errorInterceptor } from '../../../core/http/error.interceptor';
import { PersonApiService } from './person-api.service';
import { PersonPayload } from './person.model';

describe('PersonApiService', () => {
  let service: PersonApiService;
  let http: HttpTestingController;

  const payload: PersonPayload = {
    name: 'Maria',
    birth_date: '1990-05-20',
    cpf: '52998224725',
    sex: 'F',
    height: 1.65,
    weight: 60,
  };

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(withInterceptors([errorInterceptor])),
        provideHttpClientTesting(),
      ],
    });
    service = TestBed.inject(PersonApiService);
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => http.verify());

  it('uses relative URLs so the proxy decides the backend host', () => {
    service.create(payload).subscribe();

    const req = http.expectOne('/api/v1/persons');
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual(payload);
    req.flush({ id: 1, ...payload });
  });

  it('sends only filled filters and pagination params', () => {
    service.search({ name: ' mar ', cpf: '' }, { page: 2, pageSize: 5 }).subscribe();

    const req = http.expectOne((r) => r.url === '/api/v1/persons');
    expect(req.request.params.get('name')).toBe('mar');
    expect(req.request.params.has('cpf')).toBeFalse();
    expect(req.request.params.get('page')).toBe('2');
    expect(req.request.params.get('page_size')).toBe('5');
    req.flush({ items: [], total: 0, page: 2, page_size: 5, pages: 0 });
  });

  it('calls the ideal weight endpoint', () => {
    service.calculateIdealWeight(7).subscribe();

    const req = http.expectOne('/api/v1/persons/7/ideal-weight');
    expect(req.request.method).toBe('GET');
    req.flush({});
  });

  it('normalizes API errors into ApiError', (done) => {
    service.update(1, payload).subscribe({
      error: (error: ApiError) => {
        expect(error).toBeInstanceOf(ApiError);
        expect(error.code).toBe('duplicate_cpf');
        expect(error.status).toBe(409);
        done();
      },
    });

    http
      .expectOne('/api/v1/persons/1')
      .flush(
        { code: 'duplicate_cpf', message: 'CPF já cadastrado.', details: {} },
        { status: 409, statusText: 'Conflict' },
      );
  });
});
