import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  WritableSignal,
  computed,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { Observable, finalize } from 'rxjs';

import { ApiError } from '../../../../core/http/api-error';
import { ToastService } from '../../../../core/notifications/toast.service';
import { ConfirmDialog } from '../../../../shared/components/confirm-dialog/confirm-dialog';
import { Page } from '../../../../shared/models/page.model';
import { IdealWeightDialog } from '../../components/ideal-weight-dialog/ideal-weight-dialog';
import { PersonForm } from '../../components/person-form/person-form';
import { PersonList } from '../../components/person-list/person-list';
import { PersonApiService } from '../../data-access/person-api.service';
import { ageFrom, filterFromQuery, initials } from '../../data-access/person-display';
import {
  API_FIELD_TO_CONTROL,
  createPersonForm,
  toFormValue,
  toPayload,
} from '../../data-access/person-form.factory';
import { IdealWeight, Person, PersonFilter, PersonSummary, Sex } from '../../data-access/person.model';

const PAGE_SIZE = 8;
const STACKED_LAYOUT_QUERY = '(max-width: 860px)';

@Component({
  selector: 'app-person-page',
  imports: [PersonList, PersonForm, IdealWeightDialog, ConfirmDialog],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './person-page.html',
  styleUrl: './person-page.scss',
})
export class PersonPage {
  private readonly api = inject(PersonApiService);
  private readonly toast = inject(ToastService);
  private readonly editor = viewChild.required<ElementRef<HTMLElement>>('editor');

  protected readonly form = createPersonForm();

  protected readonly results = signal<Page<Person> | null>(null);
  protected readonly summary = signal<PersonSummary | null>(null);
  protected readonly query = signal('');
  protected readonly sex = signal<Sex | ''>('');
  protected readonly selected = signal<Person | null>(null);
  protected readonly idealWeight = signal<IdealWeight | null>(null);
  protected readonly confirmingDelete = signal(false);
  protected readonly saving = signal(false);
  protected readonly searching = signal(false);
  protected readonly submitted = signal(false);

  protected readonly hasSelection = computed(() => this.selected() !== null);
  protected readonly busy = computed(() => this.saving() || this.searching());

  protected readonly subtitle = computed(() => {
    const total = this.summary()?.total ?? 0;
    const registered = `${total} ${total === 1 ? 'cadastrada' : 'cadastradas'}`;
    const results = this.results();
    return results ? `${registered} · ${results.total} na lista` : registered;
  });

  protected readonly initials = initials;
  protected readonly ageFrom = ageFrom;

  private lastFilter: PersonFilter = {};

  constructor() {
    this.loadSummary();
  }

  protected create(): void {
    if (!this.validateForm()) return;
    this.run(this.saving, this.api.create(toPayload(this.form)), (person) => {
      this.toast.success(`${person.name} incluída(o) com sucesso.`);
      this.clear();
      this.refresh();
    });
  }

  protected update(): void {
    const current = this.selected();
    if (!current || !this.validateForm()) return;
    this.run(this.saving, this.api.update(current.id, toPayload(this.form)), (person) => {
      this.toast.success('Dados alterados com sucesso.');
      this.selectPerson(person);
      this.refresh();
    });
  }

  protected requestDelete(): void {
    if (this.selected()) this.confirmingDelete.set(true);
  }

  protected confirmDelete(): void {
    const current = this.selected();
    this.confirmingDelete.set(false);
    if (!current) return;
    this.run(this.saving, this.api.delete(current.id), () => {
      this.toast.success(`${current.name} excluída(o) com sucesso.`);
      this.clear();
      this.refresh();
    });
  }

  protected search(): void {
    this.lastFilter = { ...filterFromQuery(this.query()), sex: this.sex() };
    this.loadPage(1, true);
  }

  protected onSexChange(sex: Sex | ''): void {
    this.sex.set(sex);
    this.search();
  }

  protected calculateIdealWeight(): void {
    const current = this.selected();
    if (!current) return;
    this.run(this.saving, this.api.calculateIdealWeight(current.id), (result) =>
      this.idealWeight.set(result),
    );
  }

  protected loadPage(page: number, notifyEmpty = false): void {
    this.run(this.searching, this.api.search(this.lastFilter, { page, pageSize: PAGE_SIZE }), (result) => {
      if (!result.items.length && result.page > 1) {
        this.loadPage(result.pages || 1);
        return;
      }
      this.results.set(result);
      if (notifyEmpty && result.total === 0) this.toast.info('Nenhuma pessoa encontrada.');
    });
  }

  protected openPerson(person: Person): void {
    this.selectPerson(person);
    if (typeof window !== 'undefined' && window.matchMedia?.(STACKED_LAYOUT_QUERY).matches) {
      this.editor().nativeElement.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  protected clear(): void {
    this.selected.set(null);
    this.submitted.set(false);
    this.form.reset();
  }

  private selectPerson(person: Person): void {
    this.selected.set(person);
    this.submitted.set(false);
    this.form.reset(toFormValue(person));
  }

  private refresh(): void {
    this.loadSummary();
    const current = this.results();
    if (current) this.loadPage(current.page);
  }

  private loadSummary(): void {
    this.api.summarize().subscribe({
      next: (summary) => this.summary.set(summary),
      error: (error: unknown) => this.handleError(error),
    });
  }

  private validateForm(): boolean {
    this.form.markAsPristine();
    this.submitted.set(true);
    if (this.form.valid) return true;
    this.toast.error('Corrija os campos destacados.');
    return false;
  }

  private run<T>(
    busy: WritableSignal<boolean>,
    request: Observable<T>,
    onSuccess: (value: T) => void,
  ): void {
    busy.set(true);
    request.pipe(finalize(() => busy.set(false))).subscribe({
      next: onSuccess,
      error: (error: unknown) => this.handleError(error),
    });
  }

  private handleError(error: unknown): void {
    if (!(error instanceof ApiError)) {
      this.toast.error('Erro inesperado.');
      return;
    }
    if (error.status === 0 || error.status >= 500) return;

    for (const [field, message] of Object.entries(error.fieldErrors)) {
      this.form.controls[API_FIELD_TO_CONTROL[field]]?.setErrors({ server: message });
    }
    if (error.code === 'duplicate_cpf') {
      this.form.controls.cpf.setErrors({ server: error.message });
    }
    if (error.status === 404) {
      this.clear();
      this.refresh();
    }
    this.toast.error(error.message);
  }
}
