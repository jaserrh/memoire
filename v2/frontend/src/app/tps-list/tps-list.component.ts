import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-tps-list',
  templateUrl: './tps-list.component.html',
  styleUrls: ['./tps-list.component.scss']
})
export class TpsListComponent implements OnInit {
  tps: any[] = [];
  isLoading = false;
  errorMessage = '';

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.isLoading = true;
    this.authService.getTps().subscribe({
      next: (data) => {
        console.log('data',data);
        this.tps = data;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors du chargement des TPs';
        this.isLoading = false;
      }
    });
  }
}