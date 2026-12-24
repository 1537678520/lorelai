"use client";

import { useState, useMemo, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { projects as localProjects, fromApi, GITHUB_PROFILE, GITHUB_REPOS, GITHUB_APK_REPOS } from "./projectsData";
import type { Project } from "./projectsData";
import { getProjects } from "@/app/api";
import { FolderGit2, ExternalLink, Smartphone } from "lucide-react";

const GithubIcon = ({ className = "w-4 h-4" }: { className?: string }) => (
  <svg className={className} fill="currentColor" viewBox="0 0 24 24">
    <path d="M12 2C6.477 2 2 6.477 2 12c0 4.42 2.865 8.166 6.839 9.489.5.092.682-.217.682-.482 0-.237-.008-.866-.013-1.7-2.782.603-3.369-1.34-3.369-1.34-.454-1.156-1.11-1.464-1.11-1.464-.908-.62.069-.608.069-.608 1.003.07 1.531 1.03 1.531 1.03.892 1.529 2.341 1.087 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.11-4.555-4.943 0-1.091.39-1.984 1.029-2.683-.103-.253-.446-1.27.098-2.647 0 0 .84-.269 2.75 1.025A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.294 2.747-1.025 2.747-1.025.546 1.379.203 2.394.1 2.647.64.699 1.028 1.592 1.028 2.683 0 3.842-2.339 4.687-4.566 4.935.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.161 22 16.418 22 12c0-5.523-4.477-10-10-10z" />
  </svg>
);

type Filter = "all" | "apk" | "project";

export default function ProjectsPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [filter, setFilter] = useState<Filter>("all");
  const [projects, setProjects] = useState<Project[]>(localProjects);

  // 后端有数据就用后端的（后台里维护），没有就用本地 projectsData.ts
  useEffect(() => {
    getProjects()
      .then((list) => {
        if (list && list.length) setProjects(list.map(fromApi));
      })
      .catch(() => {});
  }, []);

  const filtered = useMemo(() => {
    let list = projects;
    if (filter !== "all") list = list.filter((p) => (p.kind ?? "project") === filter);
    const q = searchQuery.trim().toLowerCase();
    if (q) {
      list = list.filter(
        (p) =>
          p.name.toLowerCase().includes(q) ||
          p.description.toLowerCase().includes(q) ||
          p.techStack.some((t) => t.toLowerCase().includes(q))
      );
    }
    return list;
  }, [projects, filter, searchQuery]);

  const apkCount = projects.filter((p) => p.kind === "apk").length;

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 md:py-12 relative z-10">
      {/* 页头 */}
      <div className="mb-5 md:mb-10 text-center md:text-left">
        <div className="flex items-center gap-2 md:gap-3 mb-2 md:mb-4 justify-center md:justify-start">
          <FolderGit2 className="w-5 h-5 md:w-7 md:h-7 text-sky-500" />
          <h1 className="text-xl md:text-4xl font-black text-slate-900 dark:text-white tracking-tight">
            项目
          </h1>
        </div>
        <p className="text-slate-600 dark:text-slate-300 font-medium text-xs md:text-sm">
          从零到一，用代码构建的每一份作品 · 源码与 APK 都在 GitHub
        </p>
      </div>

      {/* GitHub 入口 */}
      <div className="mb-5 md:mb-8 grid grid-cols-1 sm:grid-cols-3 gap-2 md:gap-3">
        {[
          { href: GITHUB_PROFILE, label: "GitHub 主页", sub: "个人主页", icon: <GithubIcon className="w-4 h-4" /> },
          { href: GITHUB_REPOS, label: "全部仓库", sub: "源代码", icon: <FolderGit2 className="w-4 h-4" /> },
          { href: GITHUB_APK_REPOS, label: "APK 合集", sub: `${apkCount} 个应用`, icon: <Smartphone className="w-4 h-4" /> },
        ].map((item) => (
          <a
            key={item.label}
            href={item.href}
            target="_blank"
            rel="noopener noreferrer"
            className="group flex items-center gap-3 rounded-2xl bg-white/40 dark:bg-slate-800/50 backdrop-blur-md border border-white/40 dark:border-white/10 shadow-lg px-4 py-3 hover:scale-[1.02] transition-all duration-300"
          >
            <span className="text-sky-500">{item.icon}</span>
            <span className="flex flex-col leading-tight">
              <span className="text-xs md:text-sm font-bold text-slate-900 dark:text-white">
                {item.label}
              </span>
              <span className="text-[10px] md:text-xs text-slate-500 dark:text-slate-400">
                {item.sub} →
              </span>
            </span>
          </a>
        ))}
      </div>

      {/* 搜索 + 筛选 */}
      <div className="mb-5 md:mb-10 flex flex-col sm:flex-row items-center gap-3">
        <div className="relative w-full max-w-lg">
          <input
            type="text"
            placeholder="搜索项目名称、描述或技术栈..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-white/40 dark:bg-slate-800/50 backdrop-blur-md border border-white/40 dark:border-white/10 rounded-full px-4 py-2 md:px-6 md:py-3 pl-10 md:pl-12 text-slate-900 dark:text-white font-medium shadow-lg focus:outline-none focus:ring-2 focus:ring-sky-500 transition-all placeholder-slate-500 dark:placeholder-slate-400 text-xs md:text-sm"
          />
          <svg
            className="w-4 h-4 md:w-5 md:h-5 absolute left-3 md:left-4 top-1/2 -translate-y-1/2 text-slate-500 dark:text-slate-400"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </div>

        <div className="flex items-center gap-1.5 md:gap-2">
          {([
            ["all", "全部"],
            ["apk", "APK"],
            ["project", "项目"],
          ] as [Filter, string][]).map(([key, label]) => (
            <button
              key={key}
              onClick={() => setFilter(key)}
              className={`text-[11px] md:text-xs font-bold px-3 py-1.5 md:px-4 md:py-2 rounded-full border transition-all duration-300 ${
                filter === key
                  ? "bg-sky-500 text-white border-sky-500 shadow-lg"
                  : "bg-white/40 dark:bg-slate-800/50 text-slate-600 dark:text-slate-300 border-white/40 dark:border-white/10 hover:border-sky-400"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {/* 项目网格 */}
      <motion.div layout className="grid grid-cols-1 md:grid-cols-2 gap-3 md:gap-6">
        <AnimatePresence>
          {filtered.map((project) => {
            const isApk = project.kind === "apk";
            // APK 卡片：只保留 GitHub 入口，绝不暴露直链下载
            const href = isApk ? project.links.github || GITHUB_PROFILE : project.links.live || project.links.github || "#";
            return (
              <motion.div
                layout
                key={project.id}
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95, y: -20 }}
                transition={{ duration: 0.4, ease: "easeOut" }}
                className="h-full"
              >
                <div className="block h-full rounded-2xl md:rounded-3xl bg-white/40 dark:bg-slate-800/50 backdrop-blur-md border border-white/40 dark:border-white/10 shadow-xl overflow-hidden transition-all duration-700 hover:scale-[1.01] group relative p-4 md:p-8">
                  {/* 装饰性光晕 */}
                  <div
                    className={`absolute -top-10 -right-10 w-32 h-32 rounded-full blur-2xl transition-colors duration-700 ${
                      isApk ? "bg-emerald-500/10 group-hover:bg-emerald-500/20" : "bg-sky-500/10 group-hover:bg-sky-500/20"
                    }`}
                  />

                  <div className="flex items-start justify-between mb-3 md:mb-4 relative z-10">
                    <div className="flex items-center gap-2 min-w-0">
                      {isApk && <Smartphone className="w-4 h-4 md:w-5 md:h-5 text-emerald-500 flex-shrink-0" />}
                      <h2 className="text-lg md:text-2xl font-bold text-slate-900 dark:text-white truncate">
                        {project.name}
                      </h2>
                    </div>
                    {/* 链接图标 */}
                    <div className="flex items-center gap-2 md:gap-2.5 flex-shrink-0">
                      {project.links.github && (
                        <a
                          href={project.links.github}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors duration-300"
                          title="GitHub 仓库"
                        >
                          <svg className="w-4 h-4 md:w-5 md:h-5" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 2C6.477 2 2 6.477 2 12c0 4.42 2.865 8.166 6.839 9.489.5.092.682-.217.682-.482 0-.237-.008-.866-.013-1.7-2.782.603-3.369-1.34-3.369-1.34-.454-1.156-1.11-1.464-1.11-1.464-.908-.62.069-.608.069-.608 1.003.07 1.531 1.03 1.531 1.03.892 1.529 2.341 1.087 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.11-4.555-4.943 0-1.091.39-1.984 1.029-2.683-.103-.253-.446-1.27.098-2.647 0 0 .84-.269 2.75 1.025A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.294 2.747-1.025 2.747-1.025.546 1.379.203 2.394.1 2.647.64.699 1.028 1.592 1.028 2.683 0 3.842-2.339 4.687-4.566 4.935.359.309.678.919.678 1.852 0 1.336-.012 2.415-.012 2.743 0 .267.18.578.688.48C19.138 20.161 22 16.418 22 12c0-5.523-4.477-10-10-10z" />
                          </svg>
                        </a>
                      )}
                      {project.links.gitee && (
                        <a
                          href={project.links.gitee}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors duration-300"
                          title="Gitee"
                        >
                          <svg className="w-4 h-4 md:w-5 md:h-5" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M11.984 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.016 0zm6.09 5.333c.328 0 .593.266.592.593v1.482a.594.594 0 0 1-.593.592H9.777c-.982 0-1.778.796-1.778 1.778v5.63c0 .327.266.592.593.592h5.63c.982 0 1.778-.796 1.778-1.778v-.296a.593.593 0 0 0-.592-.593h-4.15a.592.592 0 0 1-.592-.592v-1.482c0-.326.266-.592.592-.592h6.81c.328 0 .593.266.593.592v3.408a4.74 4.74 0 0 1-4.741 4.74H7.11A4.74 4.74 0 0 1 2.37 14.81V9.186a4.74 4.74 0 0 1 4.74-4.741h10.963v.888z" />
                          </svg>
                        </a>
                      )}
                      {!isApk && project.links.live && (
                        <a
                          href={project.links.live}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors duration-300"
                          title="在线预览"
                        >
                          <ExternalLink className="w-4 h-4 md:w-5 md:h-5" />
                        </a>
                      )}
                    </div>
                  </div>

                  <p className="text-xs md:text-sm text-slate-700 dark:text-slate-200 font-medium leading-relaxed line-clamp-3 mb-3 md:mb-4 relative z-10 min-h-[48px] md:min-h-[60px]">
                    {project.description}
                  </p>

                  {/* APK 元信息 */}
                  {isApk && project.apkMeta && (
                    <div className="flex flex-wrap gap-x-4 gap-y-1 mb-3 md:mb-4 text-[10px] md:text-xs text-slate-500 dark:text-slate-400 font-medium relative z-10">
                      {project.apkMeta.version && <span>版本 {project.apkMeta.version}</span>}
                      {project.apkMeta.size && <span>{project.apkMeta.size}</span>}
                      {project.apkMeta.packageName && <span className="truncate">{project.apkMeta.packageName}</span>}
                    </div>
                  )}

                  <div className="flex flex-wrap gap-1.5 md:gap-2 relative z-10">
                    {project.techStack.map((tag) => (
                      <span
                        key={tag}
                        className={`text-[9px] md:text-[10px] font-bold tracking-wider uppercase px-2 py-0.5 md:px-3 md:py-1 rounded-md border ${
                          isApk
                            ? "text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 border-emerald-500/20"
                            : "text-sky-600 dark:text-sky-400 bg-sky-500/10 border-sky-500/20"
                        }`}
                      >
                        {tag}
                      </span>
                    ))}
                  </div>

                  {/* 底部按钮：APK 只跳 GitHub */}
                  <div className="mt-4 md:mt-6 relative z-10">
                    <a
                      href={href}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={`inline-flex items-center justify-center gap-2 w-full rounded-xl px-4 py-2 md:py-2.5 text-xs md:text-sm font-bold transition-all duration-300 ${
                        isApk
                          ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 hover:bg-emerald-500/25"
                          : "bg-sky-500/15 text-sky-700 dark:text-sky-300 border border-sky-500/30 hover:bg-sky-500/25"
                      }`}
                    >
                      {isApk ? (
                        <>
                          <GithubIcon className="w-4 h-4" /> 去 GitHub 下载
                        </>
                      ) : (
                        <>
                          <ExternalLink className="w-4 h-4" /> 查看详情
                        </>
                      )}
                    </a>
                    {isApk && (
                      <p className="mt-2 text-[10px] md:text-xs text-center text-slate-500 dark:text-slate-400">
                        本站不提供 APK 直接下载，统一从 GitHub 获取最新版
                      </p>
                    )}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>

        {filtered.length === 0 && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="col-span-full text-center py-12 md:py-20 text-slate-600 dark:text-slate-300 font-medium text-xs md:text-sm"
          >
            没有找到匹配 [{searchQuery || (filter === "apk" ? "APK" : filter === "project" ? "项目" : "")}] 的项目...
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
