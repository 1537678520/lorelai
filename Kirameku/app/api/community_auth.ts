import { request } from "./client";
import type { GitHubUser } from "./types";

export interface CommunityUser extends GitHubUser {
  username?: string;
  provider?: string;
}

export function registerCommunity(data: {
  username: string;
  password: string;
  nickname?: string;
}) {
  return request<{ code: number; message: string; data: { token: string; user: CommunityUser } }>(
    "/api/auth/community/register",
    { method: "POST", body: JSON.stringify(data) }
  );
}

export function loginCommunity(data: { username: string; password: string }) {
  return request<{ code: number; message: string; data: { token: string; user: CommunityUser } }>(
    "/api/auth/community/login",
    { method: "POST", body: JSON.stringify(data) }
  );
}

export function getCommunityMe(token: string) {
  return request<{ code: number; message: string; data: CommunityUser }>(
    "/api/auth/community/me",
    { headers: { Authorization: `Bearer ${token}` } }
  );
}
