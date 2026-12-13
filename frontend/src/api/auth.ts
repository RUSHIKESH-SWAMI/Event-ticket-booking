import type { LoginPayload, LoginResponse, RegisterPayload, User } from '../types';
import { apiClient } from './client';

export async function loginApi(payload: LoginPayload): Promise<LoginResponse> {
  const response = await apiClient.post<LoginResponse>('/auth/login', payload);
  return response.data;
}

export async function registerApi(payload: RegisterPayload): Promise<User> {
  const response = await apiClient.post<User>('/auth/register', payload);
  return response.data;
}

export async function getMeApi(): Promise<User> {
  const response = await apiClient.get<User>('/auth/me');
  return response.data;
}
