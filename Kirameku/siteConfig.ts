// siteConfig.ts - 全站配置中心

// 背景模糊度（背景设置面板里可调，默认 20；想要原图清晰就用 0）
export const siteConfig = {
  // 网站标题与博主信息
  title: "Lorelai 的小站",
  url: "https://lorelai.cn",
  authorName: "Lorelai",
  bio: "很高兴见到你",

  // 个性签名：逐句浮现，最多显示 3 句（前台按顺序循环，不会叠字）
  signatures: [
    "很高兴见到你。",
    "这里放着我喜欢的歌、看过的番，和一些随手记下的东西。",
    "慢慢来，比较快。",
  ],

  // 头像设置（换头像：把自己的图片放到 public/images/ 下再改这里）
  avatarUrl: "/images/hong.jpg",

  // 背景图是否保持清晰（true = 默认不模糊；也可在站内「设置」里调）
  defaultBgBlur: 0,

  // 亮色模式背景遮罩：背景越花/越暗，字越难读，就调高这个白色透明度（0.35~0.75）
  bgOverlay: "rgba(255,255,255,0.5)",

  // 内容文字描边（背景很花时给标题加一点阴影，可设 "" 关掉）
  textShadow: "0 1px 2px rgba(255,255,255,0.9)",

  // 背景设置
  useGradient: false,
  themeColors: ["#a18cd1", "#fbc2eb", "#a1c4fd", "#c2e9fb"],
  // 默认背景就一张（用户指定）。想多图轮换就往数组里继续加路径。
  bgImages: ["/images/bg-lorelai.webp"],

  // 默认封面图
  defaultPostCover: "/images/default-cover.jpg",

  // 照片墙预览图
  photoWallImage: "/images/photo-wall.jpg",

  // 云音乐配置（网易云音乐，走 Meting 公开接口，不需要账号）
  // 填歌单 ID 则自动拉取整个歌单，填歌曲 ID 列表则只播放指定歌曲
  // 只播一首：《命に嫌われている》25时、ナイトコードで / 初音ミク（世界计划版）
  cloudMusicPlaylistId: "",   // 歌单 ID（优先，留空则用下面的单曲列表）
  cloudMusicIds: ["2623481920"],  // 歌曲 ID 列表
  // 备选：1361159328 = カンザキイオリ（原曲版）

  // 后端 API 地址（留空，开发通过 next.config.ts rewrites 代理，生产通过 Nginx 反代）
  apiBaseUrl: "",

  // 社交链接（QQ / 微信留空即不显示对应图标）
  social: {
    github: "https://github.com/1537678520",
    gitee: "",
    google: "",
    email: "lorelai_7678@foxmail.com",
    qq: "",
    wechat: "",
  },

  // 站点信息
  buildDate: "2026-12-13T12:00:00",
  footerBadges: [
    { name: "Next.js 16", color: "text-sky-500" },
    { name: "React 19", color: "text-cyan-400" },
    { name: "Tailwind 4", color: "text-teal-400" },
  ],
  icpConfig: {
    name: "",
    link: "https://beian.miit.gov.cn/",
  },
  moeIcpConfig: {
    name: "",
    link: "https://icp.gov.moe/",
  },

  // 分类标题
  chatterTitle: "留言",
  chatterDescription: "生活、技术、随想的碎片记录",
};
