// Authentication state management using Zustand.

import { create } from "zustand";
import { persist } from "zustand/middleware";
import apiClient from "@/lib/api";

interface User {
  id: number;
  email: string;
  name: string;
  is_active: boolean;
  created_at: string;
}

interface AuthState {
  // State
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;

  // Actions
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string, name: string) => Promise<void>;
  logout: () => void;
  checkAuth: () => Promise<void>;
  setToken: (token: string) => void;
  setError: (error: string | null) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      // Initial state
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      // Actions
      login: async (email: string, password: string) => {
        try {
          set({ isLoading: true, error: null });
          const response = await apiClient.post("/api/auth/login", {
            email,
            password,
          });

          const { access_token } = response.data;
          set({ token: access_token });

          // Fetch user info
          const userResponse = await apiClient.get("/api/auth/me", {
            headers: { Authorization: `Bearer ${access_token}` },
          });

          set({
            user: userResponse.data,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          const errorMessage =
            error.response?.data?.detail || "Login failed";
          set({ error: errorMessage, isLoading: false });
          throw error;
        }
      },

      signup: async (email: string, password: string, name: string) => {
        try {
          set({ isLoading: true, error: null });
          const response = await apiClient.post("/api/auth/signup", {
            email,
            password,
            name,
          });

          const { access_token } = response.data;
          set({ token: access_token });

          // Fetch user info
          const userResponse = await apiClient.get("/api/auth/me", {
            headers: { Authorization: `Bearer ${access_token}` },
          });

          set({
            user: userResponse.data,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          const errorMessage =
            error.response?.data?.detail || "Signup failed";
          set({ error: errorMessage, isLoading: false });
          throw error;
        }
      },

      logout: () => {
        set({
          user: null,
          token: null,
          isAuthenticated: false,
          error: null,
        });
      },

      checkAuth: async () => {
        const state = useAuthStore.getState();

        // If no token exists, just return - user isn't authenticated
        if (!state.token) {
          set({ user: null, isAuthenticated: false });
          return;
        }

        try {
          // Verify the stored token is still valid by making an authenticated request
          const response = await apiClient.get("/api/auth/me");
          set({
            user: response.data,
            isAuthenticated: true,
            error: null,
          });
        } catch (error: any) {
          // If token is invalid or expired, clear auth state
          const isUnauthorized = error.response?.status === 401;
          if (isUnauthorized) {
            set({
              user: null,
              token: null,
              isAuthenticated: false,
              error: "Session expired. Please sign in again.",
            });
          } else {
            // Other errors - log but don't clear auth in case it's a network issue
            console.error("Auth verification error:", error);
          }
        }
      },

      setToken: (token: string) => {
        set({ token });
      },

      setError: (error: string | null) => {
        set({ error });
      },
    }),
    {
      name: "auth-storage",
      partialize: (state) => ({
        token: state.token,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);
