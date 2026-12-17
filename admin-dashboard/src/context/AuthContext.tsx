import React, { createContext, useContext, useEffect, useState } from "react";
import { api } from "@/lib/api";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "job_seeker" | "recruiter" | "admin";
  is_active: boolean;
  is_email_verified: boolean;
}

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  darkMode: boolean;
  toggleDarkMode: () => void;
  login: (email: string, password: string) => Promise<User>;
  registerRecruiter: (fullName: string, email: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(() => {
    const raw = localStorage.getItem("careerhub_user");
    return raw ? JSON.parse(raw) : null;
  });
  const [loading, setLoading] = useState<boolean>(true);
  const [darkMode, setDarkMode] = useState<boolean>(() => {
    return localStorage.getItem("careerhub_theme") === "dark";
  });

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
    localStorage.setItem("careerhub_theme", darkMode ? "dark" : "light");
  }, [darkMode]);

  useEffect(() => {
    const token = localStorage.getItem("careerhub_access_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get<User>("/auth/me/")
      .then((res) => {
        setUser(res.data);
        localStorage.setItem("careerhub_user", JSON.stringify(res.data));
      })
      .catch(() => {
        localStorage.removeItem("careerhub_access_token");
        localStorage.removeItem("careerhub_refresh_token");
        localStorage.removeItem("careerhub_user");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email: string, password: string) => {
    const res = await api.post("/auth/login/", { email, password });
    localStorage.setItem("careerhub_access_token", res.data.tokens.access);
    localStorage.setItem("careerhub_refresh_token", res.data.tokens.refresh);
    localStorage.setItem("careerhub_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    return res.data.user as User;
  };

  const registerRecruiter = async (fullName: string, email: string, password: string) => {
    const res = await api.post("/auth/register/", {
      full_name: fullName,
      email,
      password,
      role: "recruiter",
    });
    localStorage.setItem("careerhub_access_token", res.data.tokens.access);
    localStorage.setItem("careerhub_refresh_token", res.data.tokens.refresh);
    localStorage.setItem("careerhub_user", JSON.stringify(res.data.user));
    setUser(res.data.user);
    return res.data.user as User;
  };

  const logout = async () => {
    const refresh = localStorage.getItem("careerhub_refresh_token");
    if (refresh) {
      await api.post("/auth/logout/", { refresh }).catch(() => undefined);
    }
    localStorage.removeItem("careerhub_access_token");
    localStorage.removeItem("careerhub_refresh_token");
    localStorage.removeItem("careerhub_user");
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        darkMode,
        toggleDarkMode: () => setDarkMode((d) => !d),
        login,
        registerRecruiter,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
