import { create } from "zustand";

interface AuthState {
  accessToken: string | null;
  refreshToken: string | null;
  email: string | null;
  role: string | null;
  setSession: (access: string, refresh: string, email: string, role: string) => void;
  clearSession: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  accessToken: typeof window !== "undefined" ? localStorage.getItem("access_token") : null,
  refreshToken: typeof window !== "undefined" ? localStorage.getItem("refresh_token") : null,
  email: typeof window !== "undefined" ? localStorage.getItem("user_email") : null,
  role: typeof window !== "undefined" ? localStorage.getItem("user_role") : null,
  setSession: (access, refresh, email, role) => {
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", access);
      localStorage.setItem("refresh_token", refresh);
      localStorage.setItem("user_email", email);
      localStorage.setItem("user_role", role);
    }
    set({ accessToken: access, refreshToken: refresh, email, role });
  },
  clearSession: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("user_email");
      localStorage.removeItem("user_role");
    }
    set({ accessToken: null, refreshToken: null, email: null, role: null });
  },
}));
