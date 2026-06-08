import { Component, OnInit, ViewChild, ElementRef } from '@angular/core';
import { AuthService } from '../auth.service';

interface ChatMessage {
  role: 'user' | 'bot';
  content: string;
}

interface Conversation {
  id: number;
  pdf_filename: string | null;
  created_at: string;
  message_count: number;
}

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit {
  @ViewChild('messagesContainer') messagesContainer!: ElementRef;
  @ViewChild('messageInput') messageInput!: ElementRef;

  conversations: Conversation[] = [];
  currentConversation: number | null = null;
  messages: ChatMessage[] = [];
  userInput: string = '';
  selectedFile: File | null = null;
  isLoading: boolean = false;
  isStreaming: boolean = false;
  isCreating: boolean = false;
  showSidebar: boolean = true;

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.loadConversations();
  }

  loadConversations(): void {
    this.authService.getConversations().subscribe({
      next: (data) => this.conversations = data,
      error: (err) => console.error('Error loading conversations', err)
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.selectedFile = input.files[0];
    }
  }

  createConversation(): void {
    if (!this.selectedFile) return;
    this.isCreating = true;

    this.authService.createConversation(this.selectedFile).subscribe({
      next: (data) => {
        this.conversations.unshift({
          id: data.id,
          pdf_filename: this.selectedFile!.name,
          created_at: data.created_at,
          message_count: 0
        });
        this.selectConversation(data.id);
        this.selectedFile = null;
        this.isCreating = false;
      },
      error: (err) => {
        console.error('Error creating conversation', err);
        this.isCreating = false;
      }
    });
  }

  selectConversation(conversationId: number): void {
    this.currentConversation = conversationId;
    this.isLoading = true;

    this.authService.getConversationDetail(conversationId).subscribe({
      next: (data) => {
        this.messages = data.messages || [];
        this.isLoading = false;
        setTimeout(() => this.scrollToBottom(), 100);
      },
      error: (err) => {
        console.error('Error loading conversation', err);
        this.isLoading = false;
      }
    });
  }

  async sendMessage(): Promise<void> {
    if (!this.userInput.trim() || !this.currentConversation || this.isStreaming) return;

    const userMsg = this.userInput.trim();
    this.userInput = '';

    this.messages.push({ role: 'user', content: userMsg });
    this.scrollToBottom();

    this.messages.push({ role: 'bot', content: '' });
    this.isStreaming = true;

    try {
      await this.authService.sendChatMessage(
        this.currentConversation,
        userMsg,
        (chunk: string) => {
          this.messages[this.messages.length - 1].content += chunk;
          this.scrollToBottom();
        }
      );
    } catch (err) {
      console.error('Error sending message', err);
      this.messages[this.messages.length - 1].content = 'Error: Could not get a response.';
    } finally {
      this.isStreaming = false;
    }
  }

  deleteConversation(conversationId: number, event: Event): void {
    event.stopPropagation();
    if (!confirm('Supprimer cette conversation ?')) return;

    this.authService.deleteConversation(conversationId).subscribe({
      next: () => {
        this.conversations = this.conversations.filter(c => c.id !== conversationId);
        if (this.currentConversation === conversationId) {
          this.currentConversation = null;
          this.messages = [];
        }
      },
      error: (err) => console.error('Error deleting conversation', err)
    });
  }

  onKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  scrollToBottom(): void {
    setTimeout(() => {
      if (this.messagesContainer) {
        const el = this.messagesContainer.nativeElement;
        el.scrollTop = el.scrollHeight;
      }
    }, 50);
  }

  toggleSidebar(): void {
    this.showSidebar = !this.showSidebar;
  }
}
