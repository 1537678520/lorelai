"use client";

import { useEffect, useState } from "react";

/**
 * 逐句浮现的个性签名。
 * 一句淡出 → 下一句淡入，不会叠字。最多显示 3 句，循环播放。
 * 鼠标悬停暂停，方便阅读。
 */

interface Props {
  lines: string[];
  /** 每句停留毫秒数 */
  holdMs?: number;
  /** 淡入淡出时长 */
  fadeMs?: number;
  className?: string;
}

export default function SignatureRotator({
  lines,
  holdMs = 3200,
  fadeMs = 520,
  className = "",
}: Props) {
  const list = (lines || []).filter(Boolean).slice(0, 3);
  const [index, setIndex] = useState(0);
  const [visible, setVisible] = useState(true);
  const [paused, setPaused] = useState(false);
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReduced(mq.matches);
  }, []);

  useEffect(() => {
    if (list.length <= 1 || paused || reduced) return;
    let t1: ReturnType<typeof setTimeout>;
    let t2: ReturnType<typeof setTimeout>;

    t1 = setTimeout(() => {
      setVisible(false); // 开始淡出
      t2 = setTimeout(() => {
        setIndex((i) => (i + 1) % list.length);
        setVisible(true); // 新句子淡入
      }, fadeMs);
    }, holdMs);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
    };
  }, [index, paused, reduced, holdMs, fadeMs, list.length]);

  if (!list.length) return null;

  // 减少动效模式：直接显示第一句，不做动画
  if (reduced) {
    return <p className={className}>{list[0]}</p>;
  }

  return (
    <p
      className={`relative ${className}`}
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      aria-live="polite"
    >
      <span
        key={index}
        className="inline-block transition-all ease-out"
        style={{
          opacity: visible ? 1 : 0,
          transform: visible ? "translateY(0)" : "translateY(6px)",
          filter: visible ? "blur(0)" : "blur(3px)",
          transitionDuration: `${fadeMs}ms`,
        }}
      >
        {list[index]}
      </span>
      {/* 光标：跟随文字显示，制造"正在打字"的感觉 */}
      <span
        className="ml-0.5 inline-block w-[2px] h-[1.05em] align-[-0.12em] bg-violet-400/80"
        style={{
          opacity: visible ? 0.9 : 0,
          animation: paused ? "none" : "sigBlink 1.1s steps(2, start) infinite",
          transitionDuration: `${fadeMs}ms`,
        }}
      />
      <style>{`
        @keyframes sigBlink {
          0%, 100% { opacity: .9; }
          50% { opacity: 0; }
        }
      `}</style>
    </p>
  );
}
