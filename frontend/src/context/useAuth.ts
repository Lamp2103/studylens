import { createContext, useContext } from 'react';
import type { LoginRequest, User } from '../types';

export interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  signIn: (payload: LoginRequest) => Promise<User>;
  signOut: () => void;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

/** Hook truy cập trạng thái đăng nhập (trả về null nếu gọi ngoài AuthProvider). */
export function useOptionalAuth(): AuthContextValue | null {
  return useContext(AuthContext);
}

/** Hook truy cập trạng thái đăng nhập và hàm đăng nhập/đăng xuất. */
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth phải được sử dụng bên trong AuthProvider.');
  }
  return ctx;
}
