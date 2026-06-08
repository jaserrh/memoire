import { Component } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-td-generation',
  templateUrl: './td-generation.component.html',
  styleUrls: ['./td-generation.component.scss']
})
export class TdGenerationComponent {
  prompt: string = '';
  chapitre: string = '';
  tdResult: string = '';
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService) {}

  genererTd(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.tdResult = '';

    this.authService.generateTd(this.prompt, this.chapitre).subscribe(
      response => {
        this.isLoading = false;
        console.log('response',response);
        this.tdResult = response.result;
      },
      error => {
        this.isLoading = false;
        this.errorMessage = 'Erreur lors de la génération du TD.';
      }
    );
  }
}
