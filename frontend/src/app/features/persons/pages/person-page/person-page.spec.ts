import { registerLocaleData } from '@angular/common';
import { provideHttpClient } from '@angular/common/http';
import localePt from '@angular/common/locales/pt';
import { LOCALE_ID } from '@angular/core';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { IdealWeight, Person } from '../../data-access/person.model';
import { PersonPage } from './person-page';

describe('PersonPage', () => {
  let fixture: ComponentFixture<PersonPage>;
  let http: HttpTestingController;

  const maria: Person = {
    id: 1,
    name: 'Maria Silva',
    birth_date: '1990-05-20',
    cpf: '52998224725',
    sex: 'F',
    height: 1.65,
    weight: 60,
  };

  const mariaIdealWeight: IdealWeight = {
    person_id: 1,
    name: 'Maria Silva',
    sex: 'F',
    height: 1.65,
    weight: 60,
    ideal_weight: 57.77,
    difference: 2.23,
  };

  const el = (): HTMLElement => fixture.nativeElement;
  const button = (label: string): HTMLButtonElement =>
    Array.from(el().querySelectorAll('.editor button, .search button')).find(
      (b) => b.textContent?.trim() === label,
    ) as HTMLButtonElement;

  const searchWith = (items: Person[]) => {
    button('Pesquisar').click();
    http
      .expectOne((r) => r.url === '/api/v1/persons')
      .flush({ items, total: items.length, page: 1, page_size: 8, pages: 1 });
    fixture.detectChanges();
  };

  beforeEach(async () => {
    registerLocaleData(localePt);
    await TestBed.configureTestingModule({
      imports: [PersonPage],
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        { provide: LOCALE_ID, useValue: 'pt-BR' },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(PersonPage);
    http = TestBed.inject(HttpTestingController);
    fixture.detectChanges();
    http.expectOne('/api/v1/persons/summary').flush({ total: 1, male: 0, female: 1 });
    fixture.detectChanges();
  });

  afterEach(() => http.verify());

  it('renders the exam buttons', () => {
    for (const label of ['Incluir', 'Alterar', 'Excluir', 'Pesquisar', 'Peso ideal']) {
      expect(button(label)).withContext(label).toBeTruthy();
    }
  });

  it('keeps Alterar, Excluir and Peso ideal disabled until a searched person is selected', () => {
    expect(button('Alterar').disabled).toBeTrue();
    expect(button('Excluir').disabled).toBeTrue();
    expect(button('Peso ideal').disabled).toBeTrue();

    searchWith([maria]);
    (el().querySelector('.item') as HTMLButtonElement).click();
    fixture.detectChanges();

    expect(button('Alterar').disabled).toBeFalse();
    expect(button('Excluir').disabled).toBeFalse();
    expect(button('Peso ideal').disabled).toBeFalse();
    expect((el().querySelector('#cpf') as HTMLInputElement).value).toBe('529.982.247-25');
  });

  it('shows the ideal weight calculated by the server in a popup', () => {
    searchWith([maria]);
    (el().querySelector('.item') as HTMLButtonElement).click();
    fixture.detectChanges();

    button('Peso ideal').click();
    http.expectOne('/api/v1/persons/1/ideal-weight').flush(mariaIdealWeight);
    fixture.detectChanges();

    const dialog = el().querySelector('app-ideal-weight-dialog dialog') as HTMLDialogElement;
    expect(dialog.open).toBeTrue();
    expect(dialog.querySelector('.value strong')?.textContent?.trim()).toBe('57,77');
  });

  it('does not call the server and highlights fields when including an empty form', () => {
    expect(el().querySelectorAll('.error').length).toBe(0);

    button('Incluir').click();
    fixture.detectChanges();

    http.expectNone('/api/v1/persons');
    expect(el().querySelectorAll('.error').length).toBeGreaterThan(0);
  });

  it('searches by CPF digits when the query looks like a CPF', () => {
    const input = el().querySelector('input[type="search"]') as HTMLInputElement;
    input.value = '529.982';
    input.dispatchEvent(new Event('input'));
    button('Pesquisar').click();

    const req = http.expectOne((r) => r.url === '/api/v1/persons');
    expect(req.request.params.get('cpf')).toBe('529982');
    expect(req.request.params.has('name')).toBeFalse();
    req.flush({ items: [maria], total: 1, page: 1, page_size: 8, pages: 1 });
  });
});
