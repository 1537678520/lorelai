<script setup lang="ts">
import "vditor/dist/index.css";
import Vditor from "vditor";
import { useDark } from "@pureadmin/utils";
import { useIntervalFn } from "@vueuse/core";
import { onMounted, ref, watch, toRaw, onUnmounted } from "vue";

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
  options: {
    type: Object,
    default() {
      return {};
    }
  },
  modelValue: {
    type: String,
    default: ""
  }
});

const { isDark } = useDark();
const editor = ref<Vditor | null>(null);
const markdownRef = ref<HTMLElement | null>(null);
const editorReady = ref(false);
// 编辑器资源加载失败时自动降级为普通文本框，避免正文区整块空白
const failed = ref(false);
let pendingValue: string | null = null;

onMounted(() => {
  // 8 秒内没初始化成功就降级
  setTimeout(() => {
    if (!editorReady.value) {
      failed.value = true;
      console.warn("[Vditor] 初始化超时，已降级为普通文本框");
    }
  }, 8000);

  editor.value = new Vditor(markdownRef.value as HTMLElement, {
    ...props.options,
    // 从本地加载编辑器资源，不走 unpkg CDN（后台 CSP 只允许同源脚本）
    cdn: `${import.meta.env.BASE_URL}vditor`,
    value: props.modelValue,
    cache: {
      enable: false
    },
    fullscreen: {
      index: 10000
    },
    after() {
      editorReady.value = true;
      failed.value = false;
      if (pendingValue !== null) {
        editor.value?.setValue(pendingValue);
        pendingValue = null;
      }
      emit("after", toRaw(editor.value));
    },
    input(value: string) {
      emit("update:modelValue", value);
    },
    focus(value: string) {
      emit("focus", value);
    },
    blur(value: string) {
      emit("blur", value);
    },
    esc(value: string) {
      emit("esc", value);
    },
    ctrlEnter(value: string) {
      emit("ctrlEnter", value);
    },
    select(value: string) {
      emit("select", value);
    }
  });
});

watch(
  () => props.modelValue,
  newVal => {
    if (!editorReady.value) {
      pendingValue = newVal;
      return;
    }
    if (newVal !== editor.value?.getValue()) {
      editor.value?.setValue(newVal);
    }
  }
);

watch(
  () => isDark.value,
  newVal => {
    const { pause } = useIntervalFn(() => {
      if (editor.value.vditor) {
        newVal
          ? editor.value.setTheme("dark", "dark", "rose-pine")
          : editor.value.setTheme("classic", "light", "github");
        pause();
      }
    }, 20);
  }
);

function onFallbackInput(e: Event) {
  emit("update:modelValue", (e.target as HTMLTextAreaElement).value);
}

onUnmounted(() => {
  const editorInstance = editor.value;
  if (!editorInstance) return;
  try {
    editorInstance?.destroy?.();
  } catch (error) {
    console.log(error);
  }
});
</script>

<template>
  <div>
    <div v-show="!failed" ref="markdownRef" />
    <!-- 降级：普通文本框，功能虽少但一定能编辑 -->
    <textarea
      v-if="failed"
      class="w-full p-3 rounded border border-gray-300 dark:border-gray-600
             bg-white dark:bg-gray-800 text-sm leading-relaxed"
      style="height: 500px; font-family: ui-monospace, monospace"
      :value="modelValue"
      placeholder="支持 Markdown，例如 ## 标题、- 列表、**加粗**"
      @input="onFallbackInput"
    />
  </div>
</template>
