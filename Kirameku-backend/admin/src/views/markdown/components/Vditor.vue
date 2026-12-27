<script setup lang="ts">
import "vditor/dist/index.css";
import Vditor from "vditor";
import { useDark } from "@pureadmin/utils";
import { useIntervalFn } from "@vueuse/core";
import { onMounted, ref, watch, toRaw, onUnmounted } from "vue";
import { uploadImage } from "@/api/album";

const emit = defineEmits([
  "update:modelValue",
  "after",
  "focus",
  "blur",
  "esc",
  "ctrlEnter",
  "select"
]);

const props = defineProps({
  options: { type: Object, default() { return {}; } },
  modelValue: { type: String, default: "" }
});

const { isDark } = useDark();
const editor = ref<Vditor | null>(null);
const markdownRef = ref<HTMLElement | null>(null);
const editorReady = ref(false);
const failed = ref(false);
let pendingValue: string | null = null;

function compressImage(file: File): Promise<File> {
  return new Promise(resolve => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const MAX = 2000;
        let width = img.width;
        let height = img.height;
        if (width > MAX || height > MAX) {
          const ratio = Math.min(MAX / width, MAX / height);
          width = Math.round(width * ratio);
          height = Math.round(height * ratio);
        }
        const canvas = document.createElement("canvas");
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext("2d");
        if (!ctx) return resolve(file);
        ctx.drawImage(img, 0, 0, width, height);
        canvas.toBlob(blob => resolve(blob ? new File([blob], file.name || "image.jpg", { type: "image/jpeg" }) : file), "image/jpeg", 0.82);
      };
      img.onerror = () => resolve(file);
      img.src = reader.result as string;
    };
    reader.onerror = () => resolve(file);
    reader.readAsDataURL(file);
  });
}

async function uploadFiles(files: File[]): Promise<any> {
  const uploaded: Array<{ url: string; name?: string }> = [];
  for (const file of files) {
    const res = await uploadImage(await compressImage(file));
    uploaded.push({ url: res.url, name: file.name });
  }
  return uploaded;
}

onMounted(() => {
  setTimeout(() => {
    if (!editorReady.value) {
      failed.value = true;
      console.warn("[Vditor] 初始化超时，已降级为普通文本框");
    }
  }, 8000);

  editor.value = new Vditor(markdownRef.value as HTMLElement, {
    ...props.options,
    cdn: `${import.meta.env.BASE_URL}vditor`,
    value: props.modelValue,
    cache: { enable: false },
    fullscreen: { index: 10000 },
    // 使用后台上传接口，避免把粘贴的 base64 大字符串塞进文章正文
    upload: { url: "/api/upload/image" },
    after() {
      editorReady.value = true;
      failed.value = false;
      if (pendingValue !== null) {
        editor.value?.setValue(pendingValue);
        pendingValue = null;
      }
      emit("after", toRaw(editor.value));
    },
    input(value: string) { emit("update:modelValue", value); },
    focus(value: string) { emit("focus", value); },
    blur(value: string) { emit("blur", value); },
    esc(value: string) { emit("esc", value); },
    ctrlEnter(value: string) { emit("ctrlEnter", value); },
    select(value: string) { emit("select", value); }
  });

  // Vditor 默认会把剪贴板图片转成 data:image/base64；这里拦截后改为上传。
  const el = markdownRef.value;
  if (el) {
    el.addEventListener("paste", async (event: ClipboardEvent) => {
      const items = Array.from(event.clipboardData?.items || []);
      const imageFiles = items
        .filter(item => item.type.startsWith("image/"))
        .map(item => item.getAsFile())
        .filter(Boolean) as File[];
      if (!imageFiles.length || !editor.value) return;
      event.preventDefault();
      event.stopPropagation();
      try {
        const uploaded = await uploadFiles(imageFiles);
        const markdown = uploaded.map(item => `![${item.name || "图片"}](${item.url})`).join("\n");
        editor.value.insertValue(markdown);
        emit("update:modelValue", editor.value.getValue());
      } catch (e) {
        console.error(e);
      }
    }, true);
  }

  editor.value.vditor?.toolbar?.elements?.forEach((item: any) => {
    if (item && item.name === "upload") {
      item.hotkey = "";
    }
  });
});

watch(() => props.modelValue, newVal => {
  if (!editorReady.value) { pendingValue = newVal; return; }
  if (newVal !== editor.value?.getValue()) editor.value?.setValue(newVal);
});

watch(() => isDark.value, newVal => {
  const { pause } = useIntervalFn(() => {
    if (editor.value?.vditor) {
      newVal
        ? editor.value.setTheme("dark", "dark", "rose-pine")
        : editor.value.setTheme("classic", "light", "github");
      pause();
    }
  }, 20);
});

function onFallbackInput(e: Event) {
  emit("update:modelValue", (e.target as HTMLTextAreaElement).value);
}

onUnmounted(() => {
  try { editor.value?.destroy?.(); } catch (error) { console.log(error); }
});
</script>

<template>
  <div>
    <div v-show="!failed" ref="markdownRef" />
    <textarea
      v-if="failed"
      class="w-full p-3 rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 text-sm leading-relaxed"
      style="height: 500px; font-family: ui-monospace, monospace"
      :value="modelValue"
      placeholder="支持 Markdown，例如 ## 标题、- 列表、**加粗**"
      @input="onFallbackInput"
    />
  </div>
</template>
