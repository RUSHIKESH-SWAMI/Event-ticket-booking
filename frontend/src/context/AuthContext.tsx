import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';

import { loginApi, registerApi } from '../api/auth';
import {
  clearStoredAuth,
  getStoredTokens,
  getStoredUser,
  registerAuthFailureHandler,
  setStoredTokens,
  setStoredUser,
} from '../api/client';
import type { AuthTokens, LoginPayload, RegisterPayload, User } from '../types';

interface AuthContextValue {
  user: User | null;
  tokens: AuthTokens | null;
  isAuthenticated: boolean;
  isAdmin: boolean;
  login: (payload: LoginPayload) => Promise<User>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(() => getStoredUser());
  const [tokens, setTokens] = useState<AuthTokens | null>(() => getStoredTokens());

  const logout = useCallback(() => {
    clearStoredAuth();
    setTokens(null);
    setUser(null);
  }, []);

  useEffect(() => {
    registerAuthFailureHandler(logout);
  }, [logout]);

  const login = useCallback(async (payload: LoginPayload): Promise<User> => {
    const data = await loginApi(payload);
    const nextTokens: AuthTokens = { access: data.access, refresh: data.refresh };
    setStoredTokens(nextTokens);
    setStoredUser(data.user);
    setTokens(nextTokens);
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(
    async (payload: RegisterPayload): Promise<User> => {
      await registerApi(payload);
      // Auto-login immediately after registration so the user lands on the dashboard.
      return login({ email: payload.email, password: payload.password });
    },
    [login],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      tokens,
      isAuthenticated: Boolean(user && tokens?.access),
      isAdmin: user?.role === 'admin',
      login,
      register,
      logout,
    }),
    [user, tokens, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
