<script setup lang="ts">
import { ref, onMounted } from "vue";
import { message } from "@/utils/message";
import {
  getMusicList,
  createMusic,
  updateMusic,
  deleteMusic,
  uploadMusicAudio,
  uploadMusicCover,
  importMusicPlaylist
} from "@/api/music";
import type { MusicSong } from "@/api/music";
import { useRenderIcon } from "@/components/ReIcon/src/hooks";

defineOptions({ name: "MusicIndex" });

const loading = ref(false);
const dataList = ref<MusicSong[]>([]);
const dialogVisible = ref(false);
const dialogTitle = ref("新增歌曲");
const formRef = ref();
const uploadingAudio = ref(false);
const uploadingCover = ref(false);
const form = ref<any>({
  id: 0,
  title: "",
  artist: "",
  cover: "",
  src: "",
  lrc_url: "",
  lrc_text: "",
  source: "upload",
  netease_id: "",
  published: true,
  sort: 0
});

const rules = {
  title: [{ required: true, message: "请输入歌曲名", trigger: "blur" }],
  src: [{ required: true, message: "请输入音频地址或上传音频", trigger: "blur" }]
};

const columns: TableColumnList = [
  { label: "ID", prop: "id", width: 70 },
  {
    label: "封面",
    prop: "cover",
    width: 90,
    slot: "cover"
  },
  { label: "歌名", prop: "title", minWidth: 180 },
  { label: "歌手", prop: "artist", minWidth: 140 },
  { label: "来源", prop: "source", width: 100 },
  { label: "发布", prop: "published", width: 80, slot: "published" },
  { label: "排序", prop: "sort", width: 80 },
  {
    label: "操作",
    fixed: "right",
    width: 250,
    slot: "operation"
  }
];

async function onSearch() {
  loading.value = true;
  try {
    dataList.value = await getMusicList();
  } finally {
    loading.value = false;
  }
}

function openDialog(title: string, row?: MusicSong) {
  dialogTitle.value = title;
  if (row) {
    form.value = {
      id: row.id,
      title: row.title,
      artist: row.artist || "",
      cover: row.cover || "",
      src: row.src || "",
      lrc_url: row.lrc_url || "",
      lrc_text: row.lrc_text || "",
      source: row.source || "upload",
      netease_id: row.netease_id || "",
      published: row.published,
      sort: row.sort ?? 0
    };
  } else {
    form.value = {
      id: 0,
      title: "",
      artist: "",
      cover: "",
      src: "",
      lrc_url: "",
      lrc_text: "",
      source: "upload",
      netease_id: "",
      published: true,
      sort: 0
    };
  }
  dialogVisible.value = true;
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false);
  if (!valid) return;
  try {
    const payload = {
      title: form.value.title,
      artist: form.value.artist,
      cover: form.value.cover,
      src: form.value.src,
      lrc_url: form.value.lrc_url,
      lrc_text: form.value.lrc_text,
      source: form.value.source,
      netease_id: form.value.netease_id,
      published: form.value.published,
      sort: form.value.sort
    };
    if (form.value.id) {
      await updateMusic(form.value.id, payload);
      message("歌曲更新成功", { type: "success" });
    } else {
      await createMusic(payload);
      message("歌曲添加成功", { type: "success" });
    }
    dialogVisible.value = false;
    onSearch();
  } catch (e: any) {
    message(e?.message ?? "操作失败", { type: "error" });
  }
}

async function handleDelete(row: MusicSong) {
  try {
    await deleteMusic(row.id);
    message("删除成功", { type: "success" });
    onSearch();
  } catch (e: any) {
    message(e?.message ?? "删除失败", { type: "error" });
  }
}

async function handleAudioChange(uploadFile: any) {
  const file = uploadFile.raw || uploadFile.file || uploadFile;
  if (!file) return;
  uploadingAudio.value = true;
  try {
    const res = await uploadMusicAudio(file);
    form.value.src = res.url;
    if (!form.value.title) form.value.title = file.name?.replace(/\.[^.]+$/, "") || "";
    message("音频上传成功", { type: "success" });
  } catch (e: any) {
    message(e?.message ?? "音频上传失败", { type: "error" });
  } finally {
    uploadingAudio.value = false;
  }
}

async function handleCoverChange(uploadFile: any) {
  const file = uploadFile.raw || uploadFile.file || uploadFile;
  if (!file) return;
  uploadingCover.value = true;
  try {
    const res = await uploadMusicCover(file);
    form.value.cover = res.url;
    message("封面上传成功", { type: "success" });
  } catch (e: any) {
    message(e?.message ?? "封面上传失败", { type: "error" });
  } finally {
    uploadingCover.value = false;
  }
}

const playlistDialogVisible = ref(false);
const playlistId = ref("");
const importingPlaylist = ref(false);

async function handleImportPlaylist() {
  const id = playlistId.value.trim();
  if (!id) {
    message("请粘贴网易云歌单链接或 ID", { type: "warning" });
    return;
  }
  importingPlaylist.value = true;
  try {
    const res = await importMusicPlaylist(id);
    message(`已导入 ${res.imported} 首歌曲`, { type: "success" });
    playlistDialogVisible.value = false;
    playlistId.value = "";
    onSearch();
  } catch (e: any) {
    message(e?.message ?? "导入失败", { type: "error" });
  } finally {
    importingPlaylist.value = false;
  }
}

const previewAudio = ref<HTMLAudioElement | null>(null);
const previewRowId = ref<number | null>(null);

function previewSong(row: MusicSong) {
  if (!row.src) {
    message("这首歌没有可播放的音频地址", { type: "warning" });
    return;
  }
  if (previewRowId.value === row.id && previewAudio.value && !previewAudio.value.paused) {
    previewAudio.value.pause();
    previewRowId.value = null;
    return;
  }
  if (previewAudio.value) {
    previewAudio.value.pause();
  }
  const audio = new Audio(row.src);
  previewAudio.value = audio;
  previewRowId.value = row.id;
  audio.onended = () => { previewRowId.value = null; };
  audio.onerror = () => { previewRowId.value = null; message("音频无法播放，请检查音频地址", { type: "error" }); };
  audio.play().catch(() => { previewRowId.value = null; message("浏览器阻止了播放，请再点一次试听", { type: "warning" }); });
}

onMounted(() => onSearch());
</script>

<template>
  <div class="p-4">
    <el-card shadow="never">
      <template #header>
        <div class="flex justify-between items-center">
          <span class="font-medium">歌曲管理</span>
          <div class="flex items-center gap-2">
            <el-button
              type="success"
              :icon="useRenderIcon('ri:play-list-add-line')"
              @click="playlistDialogVisible = true"
            >
              导入网易云歌单
            </el-button>
            <el-button
              type="primary"
              :icon="useRenderIcon('ri:add-circle-line')"
              @click="openDialog('新增歌曲')"
            >
              新增歌曲
            </el-button>
          </div>
        </div>
      </template>

      <pure-table
        :data="dataList"
        :columns="columns"
        :loading="loading"
        align-whole="center"
        row-key="id"
        table-layout="auto"
      >
        <template #cover="{ row }">
          <el-image
            v-if="row.cover"
            :src="row.cover"
            :preview-src-list="[row.cover]"
            fit="cover"
            class="w-12 h-12 rounded"
          />
          <span v-else class="text-gray-400 text-xs">无</span>
        </template>

        <template #published="{ row }">
          <el-tag :type="row.published ? 'success' : 'info'" size="small">
            {{ row.published ? "已发布" : "隐藏" }}
          </el-tag>
        </template>

        <template #operation="{ row }">
          <el-button
            link
            :type="previewRowId === row.id ? 'warning' : 'success'"
            :icon="useRenderIcon(previewRowId === row.id ? 'ri:pause-circle-line' : 'ri:play-circle-line')"
            @click="previewSong(row)"
          >
            {{ previewRowId === row.id ? "停止" : "试听" }}
          </el-button>
          <el-button
            link
            type="primary"
            :icon="useRenderIcon('ri:edit-line')"
            @click="openDialog('修改歌曲', row)"
          >
            修改
          </el-button>
          <el-popconfirm
            :title="`确认删除歌曲「${row.title}」？`"
            @confirm="handleDelete(row)"
          >
            <template #reference>
              <el-button
                link
                type="danger"
                :icon="useRenderIcon('ri:delete-bin-line')"
              >
                删除
              </el-button>
            </template>
          </el-popconfirm>
        </template>
      </pure-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="620px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="歌曲名" prop="title">
          <el-input v-model="form.title" placeholder="请输入歌曲名" />
        </el-form-item>
        <el-form-item label="歌手">
          <el-input v-model="form.artist" placeholder="请输入歌手名" />
        </el-form-item>
        <el-form-item label="上传音频" prop="src">
          <div class="w-full">
            <el-upload
              :show-file-list="false"
              :auto-upload="false"
              :on-change="handleAudioChange"
              accept="audio/*"
            >
              <el-button :loading="uploadingAudio">
                {{ uploadingAudio ? "上传中..." : "选择音频文件" }}
              </el-button>
            </el-upload>
            <el-input
              v-model="form.src"
              placeholder="上传后自动填入，或直接粘贴音频 URL"
              class="mt-2"
            />
          </div>
        </el-form-item>
        <el-form-item label="封面">
          <div class="w-full">
            <el-upload
              :show-file-list="false"
              :auto-upload="false"
              :on-change="handleCoverChange"
              accept="image/*"
            >
              <el-button :loading="uploadingCover">
                {{ uploadingCover ? "上传中..." : "选择封面图片" }}
              </el-button>
            </el-upload>
            <el-input
              v-model="form.cover"
              placeholder="上传后自动填入，或直接粘贴图片 URL"
              class="mt-2"
            />
          </div>
        </el-form-item>
        <el-form-item label="歌词地址">
          <el-input v-model="form.lrc_url" placeholder="LRC 歌词文件 URL（可选）" />
        </el-form-item>
        <el-form-item label="歌词内容">
          <el-input
            v-model="form.lrc_text"
            type="textarea"
            :rows="4"
            placeholder="也可以直接粘贴 LRC 歌词（可选）"
          />
        </el-form-item>
        <el-form-item label="来源">
          <el-select v-model="form.source" style="width: 180px">
            <el-option label="本地上传/直链" value="upload" />
            <el-option label="网易云ID" value="netease" />
          </el-select>
        </el-form-item>
        <el-form-item label="网易云歌曲ID">
          <el-input v-model="form.netease_id" placeholder="可选，填写后供备用" />
        </el-form-item>
        <el-form-item label="发布">
          <el-switch v-model="form.published" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" :max="9999" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="playlistDialogVisible" title="导入网易云歌单" width="460px">
      <el-form label-width="100px">
        <el-form-item label="歌单链接 / ID">
          <el-input v-model="playlistId" placeholder="粘贴网易云歌单分享链接，或直接输入歌单 ID" />
        </el-form-item>
        <div class="text-xs text-gray-500">
          支持网易云歌单分享链接（如 music.163.com/playlist?id=...）或歌单 ID。系统会读取公开歌单并导入歌曲列表，重复歌曲自动跳过。
        </div>
      </el-form>
      <template #footer>
        <el-button @click="playlistDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="importingPlaylist" @click="handleImportPlaylist">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>
