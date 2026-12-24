<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { message } from "@/utils/message";
import { deviceDetection } from "@pureadmin/utils";
import { http } from "@/utils/http";

defineOptions({
  name: "AccountManagement"
});

const loading = ref(false);

// 密保手机
const phoneForm = reactive({ phone: "" });
const phoneDialog = ref(false);

// 密保问题（问题 + 答案）
const questionForm = reactive({ security_question: "", security_answer: "" });
const questionDialog = ref(false);

// 备用邮箱
const emailForm = reactive({ email: "" });
const emailDialog = ref(false);

// 修改密码
const pwdForm = reactive({ old_password: "", new_password: "", confirm: "" });
const pwdDialog = ref(false);

/** 真实数据：从后端拉当前账号信息 */
async function loadProfile() {
  try {
    const res: any = await http.request("get", "/api/auth/me");
    const d = res?.data ?? res;
    phoneForm.phone = d.phone || "";
    questionForm.security_question = d.security_question || "";
    emailForm.email = d.email || "";
  } catch {
    /* 未登录时忽略 */
  }
}

onMounted(loadProfile);

/** 统一保存：PUT /api/auth/me */
async function save(payload: Record<string, any>, okMsg: string, close: () => void) {
  loading.value = true;
  try {
    const res: any = await http.request("put", "/api/auth/me", { data: payload });
    if (res?.code === 0 || res?.message) {
      message(okMsg, { type: "success" });
      close();
      loadProfile();
    } else {
      message(res?.detail || "保存失败", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || e?.message || "保存失败", { type: "error" });
  } finally {
    loading.value = false;
  }
}

function savePhone() {
  const v = phoneForm.phone.trim();
  if (v && !/^1[3-9]\d{9}$/.test(v)) {
    message("请输入 11 位手机号", { type: "warning" });
    return;
  }
  save({ phone: v }, "手机号已更新", () => (phoneDialog.value = false));
}

function saveQuestion() {
  const q = questionForm.security_question.trim();
  if (q && !questionForm.security_answer.trim()) {
    message("设置了问题就必须填答案", { type: "warning" });
    return;
  }
  const payload: Record<string, any> = { security_question: q };
  if (questionForm.security_answer.trim()) {
    payload.security_answer = questionForm.security_answer.trim();
  }
  save(payload, q ? "密保问题已更新" : "已关闭密保", () => (questionDialog.value = false));
}

function saveEmail() {
  const v = emailForm.email.trim();
  if (v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) {
    message("邮箱格式不正确", { type: "warning" });
    return;
  }
  save({ email: v }, "邮箱已更新", () => (emailDialog.value = false));
}

async function savePassword() {
  if (pwdForm.new_password.length < 6) {
    message("新密码至少 6 位", { type: "warning" });
    return;
  }
  if (pwdForm.new_password !== pwdForm.confirm) {
    message("两次输入的新密码不一致", { type: "warning" });
    return;
  }
  loading.value = true;
  try {
    const res: any = await http.request("put", "/api/auth/me", {
      data: { old_password: pwdForm.old_password, new_password: pwdForm.new_password }
    });
    if (res?.code === 0 || res?.message) {
      message("密码已修改，下次请用新密码登录", { type: "success" });
      pwdDialog.value = false;
      pwdForm.old_password = pwdForm.new_password = pwdForm.confirm = "";
    } else {
      message(res?.detail || "修改失败", { type: "error" });
    }
  } catch (e: any) {
    message(e?.response?.data?.detail || "原密码不正确或修改失败", { type: "error" });
  } finally {
    loading.value = false;
  }
}

const list = ref([
  {
    key: "password",
    title: "账户密码",
    illustrate: "定期修改密码可有效保护账户安全",
    button: "修改"
  },
  { key: "phone", title: "密保手机", illustrate: "", button: "修改" },
  { key: "question", title: "密保问题", illustrate: "", button: "修改" },
  { key: "email", title: "备用邮箱", illustrate: "", button: "修改" }
]);

function subtitle(item: any) {
  switch (item.key) {
    case "phone":
      return phoneForm.phone ? `已绑定手机：${phoneForm.phone.replace(/^(\d{3})\d{4}(\d{4})$/, "$1****$2")}` : "未绑定手机号";
    case "question":
      return questionForm.security_question
        ? `已设置：${questionForm.security_question}（答案已加密保存）`
        : "未设置密保问题，密保问题可用于找回密码";
    case "email":
      return emailForm.email ? `已绑定邮箱：${emailForm.email}` : "未绑定备用邮箱";
    default:
      return item.illustrate;
  }
}

function onClick(item: any) {
  switch (item.key) {
    case "password":
      pwdDialog.value = true;
      break;
    case "phone":
      phoneDialog.value = true;
      break;
    case "question":
      questionDialog.value = true;
      break;
    case "email":
      emailDialog.value = true;
      break;
  }
}
</script>

<template>
  <div :class="['min-w-45', deviceDetection() ? 'max-w-full' : 'max-w-[70%]']">
    <h3 class="my-8!">账户管理</h3>

    <div v-for="(item, index) in list" :key="index">
      <div class="flex items-center">
        <div class="flex-1">
          <p>{{ item.title }}</p>
          <el-text class="mx-1" type="info">{{ subtitle(item) }}</el-text>
        </div>
        <el-button type="primary" text @click="onClick(item)">
          {{ item.button }}
        </el-button>
      </div>
      <el-divider />
    </div>

    <!-- 修改密码 -->
    <el-dialog v-model="pwdDialog" title="修改密码" width="420px" append-to-body>
      <el-form label-width="90px">
        <el-form-item label="原密码">
          <el-input v-model="pwdForm.old_password" type="password" show-password placeholder="当前密码" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="pwdForm.new_password" type="password" show-password placeholder="至少 6 位" />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="pwdForm.confirm" type="password" show-password placeholder="再输一次" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="pwdDialog = false">取消</el-button>
        <el-button type="primary" :loading="loading" @click="savePassword">保存</el-button>
      </template>
    </el-dialog>

    <!-- 密保手机 -->
    <el-dialog v-model="phoneDialog" title="修改密保手机" width="420px" append-to-body>
      <el-form label-width="90px">
        <el-form-item label="手机号">
          <el-input v-model="phoneForm.phone" maxlength="11" placeholder="11 位手机号，留空即解绑" />
        </el-form-item>
      </el-form>
      <p class="text-xs opacity-60">保存后立即生效，不需要短信验证。</p>
      <template #footer>
        <el-button @click="phoneDialog = false">取消</el-button>
        <el-button type="primary" :loading="loading" @click="savePhone">保存</el-button>
      </template>
    </el-dialog>

    <!-- 密保问题 -->
    <el-dialog v-model="questionDialog" title="设置密保问题" width="440px" append-to-body>
      <el-form label-width="90px">
        <el-form-item label="密保问题">
          <el-input
            v-model="questionForm.security_question"
            placeholder="例如：我喜欢的歌手是"
          />
        </el-form-item>
        <el-form-item label="答案">
          <el-input
            v-model="questionForm.security_answer"
            type="password"
            show-password
            placeholder="答案会加密保存，不显示原文"
          />
        </el-form-item>
      </el-form>
      <p class="text-xs opacity-60">
        问题留空即关闭密保。答案保存后只能校验、无法查看，忘记密码时可用它重置。
      </p>
      <template #footer>
        <el-button @click="questionDialog = false">取消</el-button>
        <el-button type="primary" :loading="loading" @click="saveQuestion">保存</el-button>
      </template>
    </el-dialog>

    <!-- 备用邮箱 -->
    <el-dialog v-model="emailDialog" title="修改备用邮箱" width="420px" append-to-body>
      <el-form label-width="90px">
        <el-form-item label="邮箱">
          <el-input v-model="emailForm.email" placeholder="留空即解绑" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="emailDialog = false">取消</el-button>
        <el-button type="primary" :loading="loading" @click="saveEmail">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style lang="scss" scoped>
.el-divider--horizontal {
  border-top: 0.1px var(--el-border-color) var(--el-border-style);
}
</style>
