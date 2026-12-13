import type { EventItem, EventPayload, EventSearchParams } from '../types';
import { apiClient } from './client';

export async function listUpcomingEventsApi(): Promise<EventItem[]> {
  const response = await apiClient.get<EventItem[]>('/events');
  return response.data;
}

export async function searchEventsApi(params: EventSearchParams): Promise<EventItem[]> {
  const cleanParams = Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== undefined && value !== ''),
  );
  const response = await apiClient.get<EventItem[]>('/events/search', { params: cleanParams });
  return response.data;
}

export async function getEventByIdApi(eventId: number): Promise<EventItem> {
  const response = await apiClient.get<EventItem>(`/events/${eventId}`);
  return response.data;
}

export async function createEventApi(payload: EventPayload): Promise<EventItem> {
  const response = await apiClient.post<EventItem>('/events', payload);
  return response.data;
}

export async function updateEventApi(eventId: number, payload: EventPayload): Promise<EventItem> {
  const response = await apiClient.put<EventItem>(`/events/${eventId}`, payload);
  return response.data;
}

export async function deleteEventApi(eventId: number): Promise<void> {
  await apiClient.delete(`/events/${eventId}`);
}

export async function addSeatsApi(eventId: number, seats: number): Promise<EventItem> {
  const response = await apiClient.post<EventItem>(`/events/${eventId}/add-seats`, { seats });
  return response.data;
}
