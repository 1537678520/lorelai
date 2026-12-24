import GroupLine from "~icons/ri/group-line";
import Question from "~icons/ri/question-answer-line";
import CheckLine from "~icons/ri/chat-check-line";
import Smile from "~icons/ri/star-smile-line";

const days = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"];

/** 真实统计：由 /api/dashboard/stats 填充（见 fetchDashboardData） */
const chartData = [
  {
    icon: GroupLine,
    bgColor: "#effaff",
    color: "#41b6ff",
    duration: 2200,
    name: "已发布文章",
    value: 0,
    percent: "",
    data: [0]
  },
  {
    icon: Question,
    bgColor: "#fff5f4",
    color: "#e85f33",
    duration: 1600,
    name: "访客数",
    value: 0,
    percent: "",
    data: [0]
  },
  {
    icon: CheckLine,
    bgColor: "#eff8f4",
    color: "#26ce83",
    duration: 1500,
    name: "评论数",
    value: 0,
    percent: "",
    data: [0]
  },
  {
    icon: Smile,
    bgColor: "#f6f4fe",
    color: "#7846e5",
    duration: 100,
    name: "留言数",
    value: 0,
    percent: "",
    data: [0]
  }
];

/** 分析概览：柱状图（近 7 天 文章 vs 访客） */
const barChartData = [
  {
    requireData: [0, 0, 0, 0, 0, 0, 0],
    questionData: [0, 0, 0, 0, 0, 0, 0]
  },
  {
    requireData: [0, 0, 0, 0, 0, 0, 0],
    questionData: [0, 0, 0, 0, 0, 0, 0]
  }
];

/** 右侧进度条：分类文章占比 */
const progressData = [
  { week: "分类1", percentage: 0, duration: 110, color: "#41b6ff" },
  { week: "分类2", percentage: 0, duration: 105, color: "#41b6ff" },
  { week: "分类3", percentage: 0, duration: 100, color: "#41b6ff" },
  { week: "分类4", percentage: 0, duration: 95, color: "#41b6ff" },
  { week: "分类5", percentage: 0, duration: 90, color: "#26ce83" },
  { week: "分类6", percentage: 0, duration: 85, color: "#26ce83" },
  { week: "分类7", percentage: 0, duration: 80, color: "#26ce83" }
].reverse();

/** 用后端真实数据覆盖卡片与图表 */
function fetchDashboardData(stats: any) {
  if (!stats?.counts) return;
  const c = stats.counts;
  chartData[0].value = c.posts ?? 0;
  chartData[1].value = c.visitors ?? 0;
  // 评论/留言数把"待审核"一起标出来，方便站长看到有新投稿
  const pc = c.pending_comments ?? 0;
  const pm = c.pending_messages ?? 0;
  chartData[2].value = c.comments ?? 0;
  chartData[3].value = c.messages ?? 0;
  if (pc > 0) chartData[2].percent = `待审 ${pc}`;
  if (pm > 0) chartData[3].percent = `待审 ${pm}`;

  const postTrend = (stats.post_trend ?? []).slice(-7).map((i: any) => i.count);
  const visitTrend = (stats.visitor_trend ?? []).slice(-7).map((i: any) => i.count);
  chartData[0].data = postTrend.length ? postTrend : [0];
  chartData[1].data = visitTrend.length ? visitTrend : [0];
  chartData[2].data = [c.comments ?? 0];
  chartData[3].data = [c.messages ?? 0];

  // 分析概览：近 7 天 文章 vs 访客
  barChartData[0].requireData = postTrend.length ? postTrend : [0];
  barChartData[0].questionData = visitTrend.length ? visitTrend : [0];
  barChartData[1].requireData = postTrend.length ? postTrend : [0];
  barChartData[1].questionData = visitTrend.length ? visitTrend : [0];

  // 右侧进度条：分类文章占比
  const cats = stats.category_distribution ?? [];
  const total = cats.reduce((a: number, i: any) => a + (i.value ?? 0), 0) || 1;
  cats.slice(0, 7).forEach((item: any, idx: number) => {
    if (progressData[idx]) {
      progressData[idx].week = item.name;
      progressData[idx].percentage = Math.round((item.value / total) * 100);
    }
  });
}

/**
 * 数据统计表 / 最新动态
 * 这里原来生成的是随机假数据，现在改成空数组：
 * 需要真实数据时由页面调用后端填充（目前显示为空表，不再假装有数据）
 */
const tableData: any[] = [];

const latestNewsData: any[] = [];

export {
  chartData,
  barChartData,
  progressData,
  tableData,
  latestNewsData,
  fetchDashboardData
};
