import { comment } from "@/router/enums";
const Layout = () => import("@/layout/index.vue");

export default {
  path: "/community",
  name: "Community",
  component: Layout,
  redirect: "/community/index",
  meta: {
    icon: "ri:user-3-line",
    title: "注册账号",
    rank: comment
  },
  children: [
    {
      path: "/community/index",
      name: "CommunityIndex",
      component: () => import("@/views/community/index.vue"),
      meta: { title: "注册账号管理" }
    }
  ]
} satisfies RouteConfigsTable;
