import type { BookEventPayload, Booking } from '../types';
import { apiClient } from './client';

export async function bookTicketsApi(eventId: number, payload: BookEventPayload): Promise<Booking> {
  const response = await apiClient.post<Booking>(`/events/${eventId}/book`, payload);
  return response.data;
}

export async function getMyBookingsApi(): Promise<Booking[]> {
  const response = await apiClient.get<Booking[]>('/bookings/me');
  return response.data;
}

export async function cancelBookingApi(bookingId: number): Promise<Booking> {
  const response = await apiClient.post<Booking>(`/bookings/${bookingId}/cancel`);
  return response.data;
}
