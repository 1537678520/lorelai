import { siteConfig } from "@/router/enums";
const Layout = () => import("@/layout/index.vue");

export default {
  path: "/site-images",
  name: "SiteImages",
  component: Layout,
  redirect: "/site-images/index",
  meta: {
    icon: "ri:image-line",
    title: "前台图片",
    rank: siteConfig - 1
  },
  children: [
    {
      path: "/site-images/index",
      name: "SiteImagesIndex",
      component: () => import("@/views/site-images/index.vue"),
      meta: {
        title: "前台图片"
      }
    }
  ]
} satisfies RouteConfigsTable;
