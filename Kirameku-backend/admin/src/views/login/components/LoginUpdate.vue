<script setup lang="ts">
import { ref, reactive } from "vue";
import Motion from "../utils/motion";
import { message } from "@/utils/message";
import type { FormInstance } from "element-plus";
import { useUserStoreHook } from "@/store/modules/user";
import { useRenderIcon } from "@/components/ReIcon/src/hooks";
import { http } from "@/utils/http";
import Lock from "~icons/ri/lock-fill";
import User from "~icons/ri/user-3-line";
import Question from "~icons/ri/question-answer-line";
import Keyhole from "~icons/ri/shield-keyhole-line";

const loading = ref(false);
const question = ref("");
const step = ref<1 | 2>(1);
const ruleForm = reactive({
  username: "",
  answer: "",
  password: "",
  repeatPassword: ""
});
const ruleFormRef = ref<FormInstance>();

const rules = {
  username: [{ required: true, message: "请输入用户名", trigger: "blur" }],
  answer: [{ required: true, message: "请输入密保答案", trigger: "blur" }],
  password: [{ required: true, message: "请输入新密码", trigger: "blur" }],
  repeatPassword: [
    {
      validator: (_r, value, callback) => {
        if (!value) callback(new Error("请再输入一次新密码"));
        else if (ruleForm.password !== value) callback(new Error("两次密码不一致"));
        else callback();
      },
      trigger: "blur"
    }
  ]
};

/** 第一步：按用户名取出密保问题 */
async function loadQuestion() {
  const u = ruleForm.username.trim();
  if (!u) {
    message("请先输入用户名", { type: "warning" });
    return;
  }
  loading.value = true;
  try {
    const res: any = await http.request("get", `/api/auth/security-question/${encodeURIComponent(u)}`);
    const q = (res?.data ?? res)?.question;
    if (q) {
      question.value = q;
      step.value = 2;
    } else {
      message("该账号未设置密保问题", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "该账号未设置密保问题", { type: "error" });
  } finally {
    loading.value = false;
  }
}

/** 第二步：答案 + 新密码 重置 */
async function onUpdate(formEl: FormInstance | undefined) {
  if (!formEl) return;
  await formEl.validate(async valid => {
    if (!valid) return;
    loading.value = true;
    try {
      const res: any = await http.request("post", "/api/auth/reset-by-answer", {
        data: {
          username: ruleForm.username.trim(),
          answer: ruleForm.answer.trim(),
          new_password: ruleForm.password
        }
      });
      if (res?.code === 0 || res?.message) {
        message("密码已重置，请用新密码登录", { type: "success" });
        onBack();
      } else {
        message(res?.detail || "重置失败", { type: "error" });
      }
    } catch (e: any) {
      message(e?.response?.data?.detail || "答案不正确", { type: "error" });
    } finally {
      loading.value = false;
    }
  });
}

function onBack() {
  useUserStoreHook().SET_CURRENTPAGE(0);
}
</script>

<template>
  <el-form ref="ruleFormRef" :model="ruleForm" :rules="rules" size="large">
    <Motion>
      <el-form-item prop="username">
        <el-input
          v-model="ruleForm.username"
          clearable
          placeholder="用户名（后台账号）"
          :prefix-icon="useRenderIcon(User)"
          :disabled="step === 2"
        />
      </el-form-item>
    </Motion>

    <Motion v-if="step === 1" :delay="120">
      <el-form-item>
        <el-button class="w-full" size="default" type="primary" :loading="loading" @click="loadQuestion">
          下一步
        </el-button>
      </el-form-item>
    </Motion>

    <template v-if="step === 2">
      <Motion :delay="120">
        <el-form-item>
          <div class="w-full rounded-md bg-[var(--el-fill-color-light)] px-3 py-2 text-sm">
            <span class="opacity-60">密保问题：</span>{{ question }}
          </div>
        </el-form-item>
      </Motion>

      <Motion :delay="160">
        <el-form-item prop="answer">
          <el-input
            v-model="ruleForm.answer"
            clearable
            placeholder="密保答案"
            :prefix-icon="useRenderIcon(Question)"
          />
        </el-form-item>
      </Motion>

      <Motion :delay="200">
        <el-form-item prop="password">
          <el-input
            v-model="ruleForm.password"
            clearable
            show-password
            placeholder="新密码（至少 6 位）"
            :prefix-icon="useRenderIcon(Lock)"
          />
        </el-form-item>
      </Motion>

      <Motion :delay="240">
        <el-form-item prop="repeatPassword">
          <el-input
            v-model="ruleForm.repeatPassword"
            clearable
            show-password
            placeholder="再输一次新密码"
            :prefix-icon="useRenderIcon(Keyhole)"
          />
        </el-form-item>
      </Motion>

      <Motion :delay="280">
        <el-form-item>
          <el-button class="w-full" size="default" type="primary" :loading="loading" @click="onUpdate(ruleFormRef)">
            重置密码
          </el-button>
        </el-form-item>
      </Motion>
    </template>

    <Motion :delay="320">
      <el-form-item>
        <el-button class="w-full" size="default" @click="onBack">返回登录</el-button>
      </el-form-item>
    </Motion>
  </el-form>
</template>
