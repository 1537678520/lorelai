import { request } from "./client";

/**
 * 关于页内容（存在后端 site_config 表，key = site_about，value = JSON 字符串）
 * 后台「关于页」可改：名字、一句话介绍、Markdown 正文、封面图。
 * 前台未设置时回落到 app/about/about.md 的原文。
 */
export interface SiteAbout {
  name?: string;      // 「你好，我是 XXX」
  subtitle?: string;  // 「Hello World, I'm XXX」
  banner?: string;    // 封面图
  body?: string;      // Markdown 正文（不含 front-matter）
}

export const SITE_ABOUT_KEY = "site_about";

export async function getSiteAbout(): Promise<SiteAbout> {
  try {
    const res = await request<Record<string, any>>("/api/site-config");
    const raw = res?.[SITE_ABOUT_KEY];
    if (!raw) return {};
    // 后端的 get_all_config 会 json.loads，所以这里可能已经是对象
    const parsed = typeof raw === "string" ? JSON.parse(raw) : raw;
    return parsed && typeof parsed === "object" ? (parsed as SiteAbout) : {};
  } catch {
    return {};
  }
}
