import { apiRequest } from "@/services/api_client";

export async function loginUser(email: string, password: string) {
  return apiRequest<{ access_token: string; refresh_token: string }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function registerUser(email: string, full_name: string, password: string) {
  return apiRequest<{ id: string; email: string; role: string }>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, full_name, password }),
  });
}

export async function fetchMe() {
  return apiRequest<{ id: string; email: string; full_name: string; role: string }>("/auth/me");
}
