import { http } from "@/utils/http";

export type MusicSong = {
  id: number;
  title: string;
  artist: string;
  cover: string;
  src: string;
  lrc_url: string;
  lrc_text: string;
  source: string;
  netease_id: string;
  published: boolean;
  sort: number;
  created_at: string;
  updated_at: string;
};

export const getMusicList = () => {
  return http.request<MusicSong[]>("get", "/api/music");
};

export const createMusic = (data: Partial<MusicSong>) => {
  return http.request<MusicSong>("post", "/api/music", { data });
};

export const updateMusic = (id: number, data: Partial<MusicSong>) => {
  return http.request<MusicSong>("put", `/api/music/${id}`, { data });
};

export const deleteMusic = (id: number) => {
  return http.request<{ ok: boolean }>("delete", `/api/music/${id}`);
};

export const uploadMusicAudio = (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  return http.request<{ url: string; size: number }>(
    "post",
    "/api/upload/audio",
    { data: formData, headers: { "Content-Type": "multipart/form-data" } }
  );
};

export const uploadMusicCover = (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  return http.request<{ url: string; orientation: string }>(
    "post",
    "/api/upload/image",
    { data: formData, headers: { "Content-Type": "multipart/form-data" } }
  );
};


export const importMusicPlaylist = (playlistId: string) => {
  return http.request<{ imported: number; total: number; playlist_id: string }>(
    "post",
    "/api/music/import/playlist",
    { data: { playlist_id: playlistId } }
  );
};
