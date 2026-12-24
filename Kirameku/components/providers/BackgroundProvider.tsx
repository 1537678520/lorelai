"use client";

import { createContext, useContext, useState, useEffect, ReactNode } from "react";
import { siteConfig } from "@/siteConfig";
import { getSiteImages } from "@/app/api/site-images";

interface BackgroundContextType {
  bgImage: string;
  bgBlur: number;
  setBgImage: (img: string) => void;
  setBgBlur: (blur: number) => void;
}

const BackgroundContext = createContext<BackgroundContextType>({
  bgImage: "",
  bgBlur: 0,
  setBgImage: () => {},
  setBgBlur: () => {},
});

export function useBackground() {
  return useContext(BackgroundContext);
}

export function BackgroundProvider({ children }: { children: ReactNode }) {
  const [bgImage, setBgImage] = useState("");
  const [bgBlur, setBgBlur] = useState(siteConfig.defaultBgBlur ?? 20);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    const savedImg = localStorage.getItem("bg-image");
    const savedBlur = localStorage.getItem("bg-blur");

    if (savedImg && siteConfig.bgImages.includes(savedImg)) {
      setBgImage(savedImg);
    } else {
      setBgImage(siteConfig.bgImages[siteConfig.bgImages.length - 1]);
    }

    setBgBlur(savedBlur !== null ? Number(savedBlur) : (siteConfig.defaultBgBlur ?? 20));
    setMounted(true);

    // 后台「前台图片」设置过背景图时优先用它（覆盖本地缓存与默认值）
    getSiteImages().then((imgs) => {
      if (imgs?.background) setBgImage(imgs.background);
    });
  }, []);

  useEffect(() => {
    if (mounted) {
      localStorage.setItem("bg-image", bgImage);
    }
  }, [bgImage, mounted]);

  useEffect(() => {
    if (mounted) {
      localStorage.setItem("bg-blur", String(bgBlur));
    }
  }, [bgBlur, mounted]);

  if (!mounted) return null;

  return (
    <BackgroundContext.Provider value={{ bgImage, bgBlur, setBgImage, setBgBlur }}>
      {children}
    </BackgroundContext.Provider>
  );
}
