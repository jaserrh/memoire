import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TdGenerationComponent } from './td-generation.component';

describe('TdGenerationComponent', () => {
  let component: TdGenerationComponent;
  let fixture: ComponentFixture<TdGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [TdGenerationComponent]
    });
    fixture = TestBed.createComponent(TdGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
