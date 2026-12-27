<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { message } from "@/utils/message";
import { http } from "@/utils/http";

defineOptions({
  name: "SiteAbout"
});

const KEY = "site_about";
const loading = ref(false);
const saving = ref(false);

/** 前台关于页的可编辑字段，保存在 site_config 表 key = site_about */
const form = reactive({
  name: "",
  subtitle: "",
  banner: "",
  body: ""
});

const DEFAULT_BODY = `## 你好，我是 Lorelai

欢迎来到 Lorelai 的小站。这里记录技术、生活和平时折腾的各种东西。`;

async function load() {
  loading.value = true;
  try {
    const res: any = await http.request("get", "/api/site-config");
    const raw = (res?.data ?? res)?.[KEY];
    if (raw) {
      const obj = typeof raw === "string" ? JSON.parse(raw) : raw;
      form.name = obj.name || "";
      form.subtitle = obj.subtitle || "";
      form.banner = obj.banner || "";
      form.body = obj.body || "";
    }
  } catch {
    /* 没配置过就留空，前台回落到 about.md */
  } finally {
    loading.value = false;
  }
}

onMounted(load);

/** 上传封面图（必须带 multipart 头，否则后端收不到 file） */
async function uploadBanner(file: any) {
  const data = new FormData();
  data.append("file", file.raw ?? file);
  loading.value = true;
  try {
    const res: any = await http.request("post", "/api/upload/image", {
      data,
      headers: { "Content-Type": "multipart/form-data" }
    });
    const url = (res?.data ?? res)?.url;
    if (url) {
      form.banner = url;
      message("封面已上传，记得点保存", { type: "success" });
    } else {
      message("上传失败：未返回地址", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "上传失败，请确认已登录", { type: "error" });
  } finally {
    loading.value = false;
  }
}

async function save() {
  saving.value = true;
  const payload = {
    name: form.name.trim(),
    subtitle: form.subtitle.trim(),
    banner: form.banner.trim(),
    body: form.body
  };
  const body = {
    key: KEY,
    value: JSON.stringify(payload),
    description: "关于页：称呼/副标题/封面/Markdown 正文"
  };
  try {
    let res: any;
    try {
      res = await http.request("put", `/api/site-config/${KEY}`, { data: body });
    } catch {
      res = await http.request("post", "/api/site-config", { data: body });
    }
    if (res?.code === 0 || res?.key || res?.value) {
      message("已保存，前台「关于」刷新即可看到", { type: "success" });
    } else {
      message("保存失败", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "保存失败", { type: "error" });
  } finally {
    saving.value = false;
  }
}

function fillDefault() {
  form.body = DEFAULT_BODY;
  message("已填入默认正文，可在此基础上改", { type: "info" });
}
</script>

<template>
  <div class="p-4">
    <el-card shadow="never" v-loading="loading">
      <template #header>
        <div class="flex items-center justify-between">
          <div>
            <span class="font-medium">关于页</span>
            <p class="mt-1 text-xs opacity-60">
              改的是前台 /about 页面。留空则用 about.md 的原文。支持 Markdown。
            </p>
          </div>
          <el-button type="primary" :loading="saving" @click="save">保存</el-button>
        </div>
      </template>

      <el-form label-width="92px">
        <el-form-item label="副标题">
          <el-input v-model="form.subtitle" placeholder="Hello World, I'm 后面那句，留空用站点昵称" />
        </el-form-item>
        <el-form-item label="名字">
          <el-input v-model="form.name" placeholder="正文标题「你好，我是 ___」" />
        </el-form-item>
        <el-form-item label="封面图">
          <div class="w-full">
            <img
              v-if="form.banner"
              :src="form.banner"
              alt="封面"
              class="mb-2 h-28 w-full rounded-lg object-cover"
            />
            <div class="flex gap-2">
              <el-upload
                :show-file-list="false"
                :auto-upload="false"
                accept="image/*"
                :on-change="(f: any) => uploadBanner(f)"
              >
                <el-button size="small" type="primary">上传封面</el-button>
              </el-upload>
              <el-button size="small" :disabled="!form.banner" @click="form.banner = ''">清除</el-button>
            </div>
          </div>
        </el-form-item>
        <el-form-item label="正文">
          <div class="w-full">
            <el-button size="small" text type="primary" @click="fillDefault">填入默认正文</el-button>
            <el-input
              v-model="form.body"
              type="textarea"
              :autosize="{ minRows: 12, maxRows: 30 }"
              placeholder="支持 Markdown：## 标题、- 列表、**加粗**、[链接](url)、> 引用"
            />
            <p class="mt-1 text-xs opacity-60">
              留空 = 前台继续用 about.md。写「## 你好，我是 某某」会自动成为正文大标题。
            </p>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>
