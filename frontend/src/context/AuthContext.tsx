import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import {
  clearAccessToken,
  getAccessToken,
  getCurrentUser,
  login as apiLogin,
  logout as apiLogout,
  setUnauthorizedHandler,
} from '../api';
import type { LoginRequest, User } from '../types';
import { AuthContext, type AuthContextValue } from './useAuth';

export interface AuthProviderProps {
  children: ReactNode;
  /** Dùng cho test để khởi tạo nhanh phiên đăng nhập mà không cần gọi /auth/me. */
  initialUser?: User | null;
}

/**
 * Quản lý phiên đăng nhập JWT, khôi phục phiên qua GET /auth/me,
 * và xóa sạch token + cache TanStack Query khi đăng xuất hoặc gặp 401 (FR01, FR12, NFR06).
 */
export function AuthProvider({ children, initialUser }: AuthProviderProps) {
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const hasInitialOverride = initialUser !== undefined;
  const [user, setUser] = useState<User | null>(initialUser ?? null);
  const [isLoading, setIsLoading] = useState<boolean>(
    () => !hasInitialOverride && Boolean(getAccessToken()),
  );

  const performSignOut = useCallback(() => {
    void apiLogout();
    queryClient.clear();
    setUser(null);
    navigate('/login', { replace: true });
  }, [navigate, queryClient]);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      queryClient.clear();
      setUser(null);
      navigate('/login', { replace: true });
    });
    return () => {
      setUnauthorizedHandler(null);
    };
  }, [navigate, queryClient]);

  useEffect(() => {
    if (hasInitialOverride) {
      return;
    }
    const token = getAccessToken();
    if (!token) {
      setIsLoading(false);
      return;
    }

    let cancelled = false;
    getCurrentUser()
      .then((me) => {
        if (!cancelled) {
          setUser(me);
        }
      })
      .catch(() => {
        if (!cancelled) {
          clearAccessToken();
          queryClient.clear();
          setUser(null);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [hasInitialOverride, queryClient]);

  const signIn = useCallback(
    async (payload: LoginRequest): Promise<User> => {
      queryClient.clear();
      const response = await apiLogin(payload);
      setUser(response.user);
      return response.user;
    },
    [queryClient],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      isLoading,
      signIn,
      signOut: performSignOut,
    }),
    [user, isLoading, signIn, performSignOut],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
