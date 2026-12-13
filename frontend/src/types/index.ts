export type UserRole = 'user' | 'admin';

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export interface LoginResponse {
  access: string;
  refresh: string;
  user: User;
}

export type EventCategory = 'concert' | 'conference' | 'sports' | 'theatre';

export interface EventItem {
  id: number;
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  date_time: string;
  ticket_price: string;
  seats_available: number;
  has_started: boolean;
  is_sold_out: boolean;
  created_at: string;
  updated_at: string;
}

export interface EventSearchParams {
  name?: string;
  venue?: string;
  category?: EventCategory | '';
  date_from?: string;
  date_to?: string;
  min_price?: string;
  max_price?: string;
}

export interface EventPayload {
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  date_time: string;
  ticket_price: string;
  seats_available: number;
}

export type BookingStatus = 'confirmed' | 'cancelled';

export interface EventSummary {
  id: number;
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  date_time: string;
  ticket_price: string;
}

export interface Booking {
  id: number;
  event: EventSummary;
  tickets: number;
  total_price: string;
  status: BookingStatus;
  booked_at: string;
  cancelled_at: string | null;
  can_cancel: boolean;
}

export interface BookEventPayload {
  tickets: number;
}

export interface ApiErrorDetail {
  code: string;
  message: string;
  details?: Record<string, string[]>;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
}
