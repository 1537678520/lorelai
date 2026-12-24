export interface Project {
  id: string;
  name: string;
  description: string;
  longDescription: string;
  coverImage: string;
  techStack: string[];
  links: {
    github?: string;
    gitee?: string;
    live?: string;
    docs?: string;
  };
  /** "apk" 类型会渲染成 APK 卡片：只给 GitHub 入口，不提供直接下载 */
  kind?: "project" | "apk";
  /** 仅 apk 卡片显示：版本号、包名、大小等你自己的信息 */
  apkMeta?: { version?: string; packageName?: string; size?: string };
  featured?: boolean;
  status: "active" | "archived" | "developing";
  statusLabel: string;
}

/**
 * GitHub 用户名和仓库只在这里改一次，APK 卡片会自动拼上仓库地址。
 * 例：GITHUB_USER = "lorelai"  →  https://github.com/lorelai
 */
export const GITHUB_USER = "1537678520"; // 已按你提供的账号填好

export const GITHUB_PROFILE = `https://github.com/${GITHUB_USER}`;
export const GITHUB_REPOS = `https://github.com/${GITHUB_USER}?tab=repositories`;
/** 所有 APK 都汇总在这一个标签页里，方便一次性浏览 */
export const GITHUB_APK_REPOS = `https://github.com/${GITHUB_USER}?tab=repositories&q=apk`;

const gh = (repo: string) => `https://github.com/${GITHUB_USER}/${repo}`;

export const projects: Project[] = [
  {
    id: "apk-demo",
    name: "示例 APK（改这里）",
    description: "安卓应用示例条目。卡片只展示简介和版本号，点击一律跳到 GitHub 仓库，不在本站提供下载。",
    longDescription:
      "把 name / description / techStack / 仓库名换成你自己的应用。源代码和 APK 全部放在 GitHub Releases 或仓库里，本站只做展示入口。",
    coverImage: "/images/projects/apk.webp",
    techStack: ["Android", "Kotlin", "Jetpack Compose"],
    links: { github: gh("REPO_NAME") },
    kind: "apk",
    apkMeta: { version: "v1.0.0", packageName: "cn.lorelai.demo", size: "--MB" },
    featured: true,
    status: "active",
    statusLabel: "维护中",
  },
];

/** 把后端 project 表的数据转换成页面用的结构（后台里加的项目也能显示） */
export function fromApi(p: {
  slug: string;
  name: string;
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
}): Project {
  const isApk = /apk/i.test(p.slug) || /apk/i.test(p.name) || /apk/i.test(p.tech_stack?.join(" ") ?? "");
  return {
    id: p.slug,
    name: p.name,
    description: p.description,
    longDescription: p.long_description,
    coverImage: p.cover_image,
    techStack: p.tech_stack ?? [],
    links: {
      github: p.link_github || undefined,
      gitee: p.link_gitee || undefined,
      live: p.link_live || undefined,
      docs: p.link_docs || undefined,
    },
    kind: isApk ? "apk" : "project",
    featured: p.is_featured,
    status: (["active", "archived", "developing"].includes(p.status) ? p.status : "developing") as Project["status"],
    statusLabel: p.status_label || "开发中",
  };
}
