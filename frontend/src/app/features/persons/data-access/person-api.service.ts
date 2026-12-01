import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_BASE_URL } from '../../../core/config/api.config';
import { Page, PageRequest } from '../../../shared/models/page.model';
import { IdealWeight, Person, PersonFilter, PersonPayload, PersonSummary } from './person.model';

@Injectable({ providedIn: 'root' })
export class PersonApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${inject(API_BASE_URL)}/persons`;

  create(payload: PersonPayload): Observable<Person> {
    return this.http.post<Person>(this.baseUrl, payload);
  }

  update(id: number, payload: PersonPayload): Observable<Person> {
    return this.http.put<Person>(`${this.baseUrl}/${id}`, payload);
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }

  search(filter: PersonFilter, page: PageRequest): Observable<Page<Person>> {
    let params = new HttpParams().set('page', page.page).set('page_size', page.pageSize);
    if (filter.name?.trim()) params = params.set('name', filter.name.trim());
    if (filter.cpf?.trim()) params = params.set('cpf', filter.cpf.trim());
    if (filter.sex) params = params.set('sex', filter.sex);
    return this.http.get<Page<Person>>(this.baseUrl, { params });
  }

  summarize(): Observable<PersonSummary> {
    return this.http.get<PersonSummary>(`${this.baseUrl}/summary`);
  }

  calculateIdealWeight(id: number): Observable<IdealWeight> {
    return this.http.get<IdealWeight>(`${this.baseUrl}/${id}/ideal-weight`);
  }
}
