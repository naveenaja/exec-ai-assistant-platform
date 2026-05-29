export interface GoogleConnectionStatus {
  connected: boolean;
  google_email: string | null;
  token_expiry: string | null;
  connected_at: string | null;
}

export interface GoogleLoginResponse {
  authorization_url: string;
  state: string;
}
