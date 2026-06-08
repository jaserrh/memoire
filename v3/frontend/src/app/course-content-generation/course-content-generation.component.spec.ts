import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CourseContentGenerationComponent } from './course-content-generation.component';

describe('CourseContentGenerationComponent', () => {
  let component: CourseContentGenerationComponent;
  let fixture: ComponentFixture<CourseContentGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [CourseContentGenerationComponent]
    });
    fixture = TestBed.createComponent(CourseContentGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
