import fs from "fs";
import path from "path";
import matter from "gray-matter";
import { unified } from "unified";
import remarkParse from "remark-parse";
import remarkRehype from "remark-rehype";
import rehypeHighlight from "rehype-highlight";
import rehypeStringify from "rehype-stringify";
import "highlight.js/styles/atom-one-dark.css";
import { siteConfig } from "@/siteConfig";
import FadeIn from "@/components/ui/FadeIn";

/** 把 Markdown 渲染成 HTML */
async function renderMarkdown(md: string) {
  const processedContent = await unified()
    .use(remarkParse)
    .use(remarkRehype, { allowDangerousHtml: true })
    .use(rehypeHighlight)
    .use(rehypeStringify, { allowDangerousHtml: true })
    .process(md);
  return processedContent.toString();
}

export const dynamic = "force-dynamic";

export default async function AboutPage() {
  const fullPath = path.join(process.cwd(), "app", "about", "about.md");
  let contentHtml = "博主很懒，还没有写自我介绍哦...";
  let coverImage = "/images/2.webp";
  let mdBody = "";
  let mdCover = "";

  try {
    const fileContents = fs.readFileSync(fullPath, "utf8");
    const { data, content } = matter(fileContents);

    if (data.cover) mdCover = data.cover;
    mdBody = content;
    coverImage = mdCover || coverImage;
    contentHtml = await renderMarkdown(content);
  } catch (e) {
    console.error("读取 about.md 失败", e);
  }

  // 后台「关于页」改过就用后台的，没改就回落到 about.md
  let aboutTitle = "";
  let aboutAvatar = "";
  let aboutSubtitle = "";
  try {
    const API_BASE = process.env.API_BASE_URL || "http://127.0.0.1:8000";
    const res = await fetch(`${API_BASE}/api/site-config`, { cache: "no-store" });
    if (res.ok) {
      const all = (await res.json()) as Record<string, any>;
      const raw = all?.site_about;
      const cfg = raw ? (typeof raw === "string" ? JSON.parse(raw) : raw) : null;
      if (cfg && typeof cfg === "object") {
        if (cfg.banner) coverImage = cfg.banner;
        if (cfg.avatar) aboutAvatar = cfg.avatar;
        if (cfg.name) aboutTitle = cfg.name;
        if (cfg.subtitle) aboutSubtitle = cfg.subtitle;
        if (cfg.body) {
          mdBody = cfg.body;
          contentHtml = await renderMarkdown(cfg.body);
        }
        // 只改了称呼没改正文时，替换正文标题行里的名字
        if (cfg.name && !cfg.body && /你好，我是/.test(mdBody)) {
          const patched = mdBody.replace(/你好，我是[^\n]*/, `你好，我是 ${cfg.name}`);
          contentHtml = await renderMarkdown(patched);
        }
      }
    }
  } catch {
    /* 后端不可达时保持 about.md 的内容 */
  }

  return (
    <FadeIn className="w-full max-w-4xl mx-auto py-6 md:py-12 px-4 sm:px-10 relative z-10">
      <div className="bg-white/40 dark:bg-slate-800/50 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/40 dark:border-white/10 overflow-hidden transition-colors duration-700">

        {/* 封面大图 */}
        <div className="w-full h-36 md:h-64 relative bg-slate-200 dark:bg-slate-700 overflow-hidden group">
          <img
            src={coverImage}
            alt="About Hero"
            className="w-full h-full object-cover opacity-90 transition-transform duration-1000 group-hover:scale-105"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 to-transparent" />
        </div>

        <div className="px-4 md:px-16 pb-8 md:pb-16 relative">
          {/* 头像 */}
          <div className="w-24 h-24 md:w-32 md:h-32 -mt-12 md:-mt-16 relative z-20">
            <div className="w-full h-full rounded-full overflow-hidden bg-slate-100 dark:bg-slate-800
                            ring-1 ring-slate-900/10 dark:ring-white/15
                            shadow-[0_4px_16px_-8px_rgba(15,23,42,0.2)]
                            transition-all duration-500 hover:scale-[1.02] hover:shadow-[0_6px_24px_-6px_rgba(15,23,42,0.28)]">
              <img
                src={aboutAvatar || siteConfig.avatarUrl}
                alt="avatar"
                className="w-full h-full object-cover"
              />
            </div>
          </div>

          {/* 标题区 */}
          <div className="mt-4 md:mt-6 mb-5 md:mb-8 border-b border-slate-300/50 dark:border-slate-700 pb-5 md:pb-8">
            <h1 className="text-2xl md:text-5xl font-black text-slate-900 dark:text-white tracking-tight mb-2 md:mb-3 transition-colors duration-700">
              关于我
            </h1>
            <p className="text-sm md:text-lg text-indigo-600 dark:text-indigo-400 font-bold tracking-widest uppercase transition-colors duration-700">
              Hello World, I&apos;m {aboutSubtitle || siteConfig.authorName}
            </p>
          </div>

          {/* Markdown 正文 */}
          <div className="relative">
            <style>{`
              .prose pre {
                background-color: #282c34 !important;
                color: #abb2bf !important;
                padding: 1.25rem !important;
                border-radius: 0.75rem !important;
                overflow-x: auto !important;
                box-shadow: inset 0 0 10px rgba(0,0,0,0.3) !important;
                margin-top: 1.5rem !important;
                margin-bottom: 1.5rem !important;
              }
              .prose pre code {
                background-color: transparent !important;
                padding: 0 !important;
                color: inherit !important;
                font-size: 0.9em !important;
                font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace !important;
              }
              .prose code::before, .prose code::after { content: none !important; }
              .prose p code, .prose li code {
                background-color: rgba(99, 102, 241, 0.1) !important;
                color: #6366f1 !important;
                padding: 0.2rem 0.4rem !important;
                border-radius: 0.375rem !important;
                font-weight: 600 !important;
              }
              .dark .prose p code, .dark .prose li code {
                background-color: rgba(99, 102, 241, 0.2) !important;
                color: #818cf8 !important;
              }
              .prose h2 {
                font-size: 1.75rem !important;
                font-weight: 800 !important;
                margin-bottom: 1rem !important;
                margin-top: 2.5rem !important;
                color: inherit !important;
              }
              .prose h3 {
                font-size: 1.25rem !important;
                font-weight: 700 !important;
                margin-bottom: 0.75rem !important;
                color: inherit !important;
              }
              .prose p {
                font-size: 1.05rem !important;
                line-height: 1.85 !important;
                color: inherit !important;
              }
              .prose ul {
                list-style-type: disc !important;
                padding-left: 1.5rem !important;
              }
              .prose blockquote {
                border-left: 4px solid #6366f1 !important;
                padding-left: 1rem !important;
                margin: 1.5rem 0 !important;
                color: #64748b !important;
                font-style: italic !important;
              }
              .dark .prose blockquote {
                color: #94a3b8 !important;
              }
              .prose img {
                display: block !important;
                margin: 2rem auto !important;
                border-radius: 1.5rem !important;
                box-shadow: 0 20px 50px rgba(0,0,0,0.15) !important;
                max-width: 100% !important;
                height: auto !important;
              }
              .prose a {
                color: #6366f1 !important;
                text-decoration: underline !important;
                text-underline-offset: 3px !important;
              }
              .dark .prose a {
                color: #818cf8 !important;
              }
              .prose strong {
                color: inherit !important;
                font-weight: 700 !important;
              }
            `}</style>

            <div
              className="prose prose-sm md:prose-lg prose-slate dark:prose-invert max-w-none text-slate-800 dark:text-slate-200 transition-colors duration-700 leading-relaxed"
              dangerouslySetInnerHTML={{ __html: contentHtml }}
            />
          </div>
        </div>
      </div>
    </FadeIn>
  );
}
