<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { message } from "@/utils/message";
import { http } from "@/utils/http";

defineOptions({
  name: "SiteImages"
});

const KEY = "site_images";
const loading = ref(false);
const saving = ref(false);
const token = () => localStorage.getItem("user-info") && JSON.parse(localStorage.getItem("user-info") as string)?.accessToken;

/**
 * 四项前台图片，保存到后端 site_config 表（key = site_images，值是 JSON 字符串）
 * 前台未取到值时自动回落到 siteConfig.ts 里的默认路径
 */
const items = reactive([
  {
    key: "avatar",
    label: "头像",
    tip: "首页头像卡与关于页的大头像",
    fallback: "/images/hong.jpg",
    value: ""
  },
  {
    key: "background",
    label: "全站背景图",
    tip: "所有页面铺底的大图，建议 2560×1440",
    fallback: "/images/bg-lorelai.webp",
    value: ""
  },
  {
    key: "postCover",
    label: "文章默认封面",
    tip: "文章没单独设置封面时用它",
    fallback: "/images/default-cover.jpg",
    value: ""
  },
  {
    key: "photoWall",
    label: "照片墙预览图",
    tip: "首页照片墙卡片的预览图",
    fallback: "/images/photo-wall.jpg",
    value: ""
  }
]);

function preview(item: any) {
  return item.value || item.fallback;
}

async function load() {
  loading.value = true;
  try {
    const res: any = await http.request("get", "/api/site-config");
    const raw = (res?.data ?? res)?.[KEY];
    if (raw) {
      const obj = typeof raw === "string" ? JSON.parse(raw) : raw;
      items.forEach((it) => {
        if (obj[it.key]) it.value = obj[it.key];
      });
    }
  } catch {
    /* 没配置过就保持空，用默认图 */
  } finally {
    loading.value = false;
  }
}

onMounted(load);

/** 上传图片到后端 /api/upload/image（本地存储，存 backend/uploads/） */
async function upload(item: any, file: any) {
  const form = new FormData();
  form.append("file", file.raw ?? file);
  loading.value = true;
  try {
    const res: any = await http.request("post", "/api/upload/image", {
      data: form,
      headers: { "Content-Type": "multipart/form-data" }
    });
    const url = (res?.data ?? res)?.url;
    if (url) {
      item.value = url;
      message("上传成功，记得点右上角保存", { type: "success" });
    } else {
      message("上传失败：未返回地址", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "上传失败，请确认已登录", { type: "error" });
  } finally {
    loading.value = false;
  }
}

function reset(item: any) {
  item.value = "";
  message("已清空，保存后前台会用默认图", { type: "info" });
}

/** 保存全部：PUT /api/site-config/{key}，不存在则先 POST */
async function saveAll() {
  saving.value = true;
  const payload: Record<string, string> = {};
  items.forEach((it) => {
    if (it.value) payload[it.key] = it.value;
  });
  const body = {
    key: KEY,
    value: JSON.stringify(payload),
    description: "前台图片：头像/背景/默认封面/照片墙"
  };
  try {
    let res: any;
    try {
      res = await http.request("put", `/api/site-config/${KEY}`, { data: body });
    } catch {
      res = await http.request("post", "/api/site-config", { data: body });
    }
    if (res?.code === 0 || res?.key || res?.value) {
      message("已保存，刷新前台即可看到", { type: "success" });
    } else {
      message("保存失败", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "保存失败", { type: "error" });
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <div class="p-4">
    <el-card shadow="never">
      <template #header>
        <div class="flex items-center justify-between">
          <div>
            <span class="font-medium">前台图片</span>
            <p class="mt-1 text-xs opacity-60">
              这里改的是前台实际显示的图。上传后点「保存全部」，前台刷新即可看到。
            </p>
          </div>
          <el-button type="primary" :loading="saving" @click="saveAll">保存全部</el-button>
        </div>
      </template>

      <el-row :gutter="20" v-loading="loading">
        <el-col v-for="item in items" :key="item.key" :xs="24" :sm="12" :md="12" :lg="6">
          <el-card class="mb-4" shadow="hover">
            <div class="mb-2 flex items-center justify-between">
              <span class="font-medium">{{ item.label }}</span>
              <el-tag v-if="item.value" type="success" size="small">已自定义</el-tag>
              <el-tag v-else size="small">默认</el-tag>
            </div>

            <div class="preview-box">
              <img :src="preview(item)" :alt="item.label" />
            </div>

            <p class="my-2 text-xs opacity-60">{{ item.tip }}</p>
            <p class="mb-3 break-all text-xs opacity-45">{{ preview(item) }}</p>

            <div class="flex gap-2">
              <el-upload
                :show-file-list="false"
                :auto-upload="false"
                accept="image/*"
                :on-change="(f: any) => upload(item, f)"
              >
                <el-button size="small" type="primary">上传替换</el-button>
              </el-upload>
              <el-button size="small" :disabled="!item.value" @click="reset(item)">恢复默认</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<style lang="scss" scoped>
.preview-box {
  width: 100%;
  height: 140px;
  overflow: hidden;
  border-radius: 8px;
  background: var(--el-fill-color-light);

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}
</style>
