import { request } from "./client";

/**
 * 前台图片设置（存在后端 site_config 表，key = site_images，value = JSON 字符串）
 * 后台「前台图片」页面可上传替换，前台未设置时自动回落到 siteConfig.ts 的默认值。
 */
export interface SiteImages {
  avatar?: string;        // 头像
  background?: string;    // 全站背景图
  postCover?: string;     // 文章默认封面
  photoWall?: string;     // 照片墙预览图
}

export const SITE_IMAGES_KEY = "site_images";

export async function getSiteImages(): Promise<SiteImages> {
  try {
    const res = await request<Record<string, any>>("/api/site-config");
    const raw = res?.[SITE_IMAGES_KEY];
    if (!raw) return {};
    // 后端的 get_all_config 会自动 json.loads，所以这里可能已经是对象
    const parsed = typeof raw === "string" ? JSON.parse(raw) : raw;
    return parsed && typeof parsed === "object" ? (parsed as SiteImages) : {};
  } catch {
    return {};
  }
}
