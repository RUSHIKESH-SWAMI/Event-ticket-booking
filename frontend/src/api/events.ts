import type { EventItem, EventSearchParams } from '../types';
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
