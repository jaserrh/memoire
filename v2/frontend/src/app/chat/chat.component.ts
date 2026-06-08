import { Component, OnInit, ViewChild, ElementRef, AfterViewChecked } from '@angular/core';
import { AuthService } from '../auth.service';
import { marked } from 'marked';
marked.use({ async: false });
interface ChatMessage {
  role: 'user' | 'bot';
  content: string;
  html?: string;
}

interface Conversation {
  id: number;
  course_text: string;
  created_at: string;
  

}



@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit, AfterViewChecked {
  @ViewChild('chatContainer') chatContainer!: ElementRef;

  courseText = '';
  courseLoaded = false;
  messages: ChatMessage[] = [];
  userInput = '';
  loading = false;
  conversationId: number | null = null;
  conversations: Conversation[] = [];
  inputMode: 'text' | 'pdf' = 'text';
  selectedFile: File | null = null;

  constructor(private authService: AuthService) {}

  ngOnInit() {
    this.loadConversations();
  }

  ngAfterViewChecked() {
    this.scrollToBottom();
  }

  loadConversations() {
    this.authService.getChatHistory().subscribe({
      next: (res) => this.conversations = res,
      error: (err) => console.error(err)
    });
  }

  selectConversation(conv: Conversation) {
    this.conversationId = conv.id;
    this.courseLoaded = true;
    this.messages = [];
    this.loading = true;

    this.authService.getConversation(conv.id).subscribe({
      next: (res) => {
        this.messages = res.messages.map((m: any) => ({
          role: m.role,
          content: m.content,
          html: m.role === 'bot' ? marked.parseInline(m.content) as string : undefined

        }));
        this.loading = false;
      },
      error: (err) => {
        console.error(err);
        this.loading = false;
      }
    });
  }

  loadCourse() {
    if (!this.courseText.trim()) return;

    this.loading = true;
    this.authService.chatbotSend('__LOAD_COURSE__', this.courseText).subscribe({
      next: (res) => {
        this.conversationId = res.conversation_id;
        this.courseLoaded = true;
        this.messages.push({
          role: 'bot',
          content: res.response,
          html: marked.parseInline(res.response) as string

        });
        this.loading = false;
        this.loadConversations();
      },
      error: (err) => {
        console.error(err);
        this.loading = false;
      }
    });
  }

  sendMessage() {
    if (!this.userInput.trim() || this.loading) return;

    const msg = this.userInput.trim();
    this.userInput = '';
    this.messages.push({ role: 'user', content: msg });
    this.loading = true;

    this.authService.chatbotSend(msg, '', this.conversationId!).subscribe({
      next: (res) => {
        this.messages.push({
          role: 'bot',
          content: res.response,
          html: marked.parseInline(res.response) as string

        });
        this.loading = false;
      },
      error: (err) => {
        console.error(err);
        this.messages.push({ role: 'bot', content: 'Erreur lors de la communication avec le serveur.' });
        this.loading = false;
      }
    });
  }

  newConversation() {
    this.conversationId = null;
    this.courseLoaded = false;
    this.courseText = '';
    this.messages = [];
    this.selectedFile = null;
    this.inputMode = 'text';
}


  onKeyPress(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }
  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files[0]) {
        this.selectedFile = input.files[0];
    }
}

onDrop(event: DragEvent) {
    event.preventDefault();
    if (event.dataTransfer?.files && event.dataTransfer.files[0]) {
        this.selectedFile = event.dataTransfer.files[0];
    }
}

uploadPdf() {
    if (!this.selectedFile || this.loading) return;

    this.loading = true;
    this.authService.chatbotSendPdf(this.selectedFile).subscribe({
        next: (res) => {
            this.conversationId = res.conversation_id;
            this.courseLoaded = true;
            this.messages.push({
                role: 'bot',
                content: res.response,
                html: marked.parseInline(res.response) as string
            });
            this.loading = false;
            this.loadConversations();
        },
        error: (err) => {
            console.error(err);
            this.loading = false;
        }
    });
}


  private scrollToBottom() {
    if (this.chatContainer) {
      const el = this.chatContainer.nativeElement;
      el.scrollTop = el.scrollHeight;
    }
  }
}
