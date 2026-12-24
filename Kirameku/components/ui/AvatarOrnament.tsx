"use client";

import { useEffect, useState } from "react";

/**
 * 头像外框：极简描边 + 柔和投影。
 * 不要渐变光环、不要粒子、不要旋转——干净、克制、有分量。
 *
 * 细节：
 * - 外圈 1px 半透明描边（浅色下深、深色下浅），不抢头像本身
 * - 一圈极淡的白色呼吸光晕，鼠标悬停时轻微加深
 * - 悬停微放大 1.02，不变形
 */
export default function AvatarOrnament({
  size = 96,
  children,
}: {
  size?: number;
  children: React.ReactNode;
}) {
  const [hover, setHover] = useState(false);
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduced(mq.matches);
  }, []);

  return (
    <div
      className="relative flex-shrink-0"
      style={{ width: size, height: size }}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      {/* 柔和的外投影，代替光圈 */}
      <div
        className="absolute inset-0 rounded-full transition-all duration-500 ease-out"
        style={{
          width: size,
          height: size,
          boxShadow: hover
            ? "0 6px 24px -6px rgba(15,23,42,0.28)"
            : "0 4px 16px -8px rgba(15,23,42,0.20)",
          transform: hover ? "scale(1.02)" : "scale(1)",
        }}
      />

      {/* 描边容器 */}
      <div
        className="absolute inset-0 m-auto rounded-full overflow-hidden transition-all duration-500 ease-out
                   ring-1 ring-slate-900/10 dark:ring-white/15
                   bg-slate-100 dark:bg-slate-800"
        style={{
          width: size,
          height: size,
          transform: hover ? "scale(1.02)" : "scale(1)",
        }}
      >
        {children}
      </div>

      {/* 极细的内高光，让边缘更利落（纯 CSS，无动画） */}
      <div
        className="pointer-events-none absolute inset-0 m-auto rounded-full"
        style={{
          width: size,
          height: size,
          boxShadow: "inset 0 0 0 1px rgba(255,255,255,0.35)",
        }}
      />
    </div>
  );
}
