<script setup lang="ts">
import { ref, reactive, onMounted } from "vue";
import { message } from "@/utils/message";
import { getCommunityUsers, getCommunityUserCount, updateCommunityUserStatus } from "@/api/community-user";
import type { CommunityUserItem } from "@/api/community-user";

defineOptions({ name: "CommunityIndex" });

const loading = ref(false);
const dataList = ref<CommunityUserItem[]>([]);
const pagination = reactive({ total: 0, pageSize: 20, currentPage: 1, background: true });

const columns: TableColumnList = [
  { label: "ID", prop: "id", width: 60 },
  { label: "用户名", prop: "username", minWidth: 140 },
  { label: "昵称", prop: "nickname", minWidth: 140 },
  { label: "简介", prop: "bio", minWidth: 180, showOverflowTooltip: true },
  { label: "状态", prop: "status", width: 90, slot: "status" },
  { label: "注册时间", prop: "created_at", minWidth: 170, formatter: ({ created_at }) => created_at?.replace("T", " ").slice(0, 19) ?? "" },
  { label: "操作", fixed: "right", width: 120, slot: "operation" }
];

async function onSearch() {
  loading.value = true;
  try {
    const [list, count] = await Promise.all([
      getCommunityUsers({ page: pagination.currentPage, size: pagination.pageSize }),
      getCommunityUserCount()
    ]);
    dataList.value = list;
    pagination.total = count.count;
  } finally {
    loading.value = false;
  }
}

async function toggleStatus(row: CommunityUserItem) {
  const status = row.status === "active" ? "disabled" : "active";
  await updateCommunityUserStatus(row.id, status);
  message(status === "active" ? "账号已启用" : "账号已停用", { type: "success" });
  onSearch();
}

onMounted(() => onSearch());
</script>

<template>
  <div class="p-4">
    <el-card shadow="never">
      <template #header>
        <div class="flex items-center justify-between">
          <span class="font-medium">注册账号管理</span>
          <span class="text-sm text-gray-400">共 {{ pagination.total }} 个账号</span>
        </div>
      </template>
      <pure-table
        :data="dataList"
        :columns="columns"
        :loading="loading"
        :pagination="pagination"
        align-whole="center"
        row-key="id"
        table-layout="auto"
      >
        <template #status="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'danger'" size="small">
            {{ row.status === "active" ? "正常" : "已停用" }}
          </el-tag>
        </template>
        <template #operation="{ row }">
          <el-button link :type="row.status === 'active' ? 'danger' : 'success'" @click="toggleStatus(row)">
            {{ row.status === "active" ? "停用" : "启用" }}
          </el-button>
        </template>
      </pure-table>
    </el-card>
  </div>
</template>
