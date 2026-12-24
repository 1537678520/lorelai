import { request } from "./client";

export interface ProjectItem {
  id: number;
  name: string;
  slug: string;
  description: string;
  long_description: string;
  cover_image: string;
  tech_stack: string[];
  link_github: string;
  link_gitee: string;
  link_live: string;
  link_docs: string;
  status: string;
  status_label: string;
  is_featured: boolean;
  sort: number;
  created_at: string;
}

/** 后端不可达时返回空数组，页面回落到本地 projectsData.ts */
export function getProjects() {
  return request<ProjectItem[]>("/api/projects").catch(() => [] as ProjectItem[]);
}

export function getProjectBySlug(slug: string) {
  return request<ProjectItem>(`/api/projects/${slug}`);
}
