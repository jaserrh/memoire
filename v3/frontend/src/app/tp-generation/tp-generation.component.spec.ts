import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TpGenerationComponent } from './tp-generation.component';

describe('TpGenerationComponent', () => {
  let component: TpGenerationComponent;
  let fixture: ComponentFixture<TpGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [TpGenerationComponent]
    });
    fixture = TestBed.createComponent(TpGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
