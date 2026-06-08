import { Component } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-tp-generation',
  templateUrl: './tp-generation.component.html',
  styleUrls: ['./tp-generation.component.scss']
})
export class TpGenerationComponent {
  prompt: string = '';
  chapitre: string = '';
  tpResult: string = '';
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService) {}

  genererTp(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.tpResult = '';

    this.authService.generateTp(this.prompt, this.chapitre).subscribe(
      response => {
        this.isLoading = false;
        console.log('response',response);
        this.tpResult = response.result;
      },
      error => {
        this.isLoading = false;
        this.errorMessage = 'Erreur lors de la génération du TP.';
      }
    );
  }
}
