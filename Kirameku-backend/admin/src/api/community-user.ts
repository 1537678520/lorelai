import { http } from "@/utils/http";

export type CommunityUserItem = {
  id: number;
  username: string;
  nickname: string;
  avatar: string;
  bio: string;
  status: string;
  created_at: string;
};

export const getCommunityUsers = (params?: { page?: number; size?: number }) => {
  return http.request<CommunityUserItem[]>("get", "/api/community/admin/users", { params });
};

export const getCommunityUserCount = () => {
  return http.request<{ count: number }>("get", "/api/community/admin/users/count");
};

export const updateCommunityUserStatus = (userId: number, status: string) => {
  return http.request("put", `/api/community/admin/users/${userId}/status`, { data: { status } });
};
