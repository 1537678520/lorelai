import { album } from "@/router/enums";
const Layout = () => import("@/layout/index.vue");

export default {
  path: "/music",
  name: "Music",
  component: Layout,
  redirect: "/music/index",
  meta: {
    icon: "ri:music-2-line",
    title: "歌曲管理",
    rank: album
  },
  children: [
    {
      path: "/music/index",
      name: "MusicIndex",
      component: () => import("@/views/music/index.vue"),
      meta: {
        title: "歌曲管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
