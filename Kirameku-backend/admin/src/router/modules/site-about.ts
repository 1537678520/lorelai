import { siteConfig } from "@/router/enums";
const Layout = () => import("@/layout/index.vue");

export default {
  path: "/site-about",
  name: "SiteAbout",
  component: Layout,
  redirect: "/site-about/index",
  meta: {
    icon: "ri:user-heart-line",
    title: "关于页",
    rank: siteConfig - 0.5
  },
  children: [
    {
      path: "/site-about/index",
      name: "SiteAboutIndex",
      component: () => import("@/views/site-about/index.vue"),
      meta: {
        title: "关于页"
      }
    }
  ]
} satisfies RouteConfigsTable;
