<template>
    <div class="loading" v-if="isLoading && isShow">
        <img src="@/assets/loading/loading.svg" class="circle">
    </div>
    <div class="data-container" v-if="!isLoading">
        <div class="header">
            <h1>网站统计</h1>
        </div>

        <div class="period-tabs">
            <button v-for="p in periods" :key="p.key"
                :class="['period-btn', { active: period === p.key }]"
                @click="switchPeriod(p.key)">{{ p.label }}</button>
        </div>

        <div class="metric-grid">
            <div class="metric-card" v-for="m in metrics" :key="m.key">
                <div class="metric-label">{{ m.label }}</div>
                <div class="metric-value" :style="{ color: m.color }">{{ m.value }}</div>
                <div class="metric-sub" v-if="m.sub">{{ m.sub }}</div>
            </div>
        </div>

        <div class="chart-section">
            <div class="chart-header">
                <div class="chart-tabs">
                    <button v-for="t in chartTypes" :key="t.key"
                        :class="['chart-tab', { active: chartType === t.key }]"
                        @click="chartType = t.key; fetchTrends()">{{ t.label }}</button>
                </div>
                <div class="chart-legend">
                    <span class="legend-line solid">当前</span>
                    <span class="legend-line dashed" v-if="compareData.length">对比</span>
                </div>
            </div>
            <div class="chart-body" v-if="chartData.length">
                <svg :viewBox="'0 0 ' + svgW + ' ' + svgH" class="chart-svg" preserveAspectRatio="none">
                    <polyline :points="svgMainLine" fill="none" stroke="#007bff" stroke-width="2" />
                    <polyline v-if="svgCompareLine" :points="svgCompareLine" fill="none" stroke="#fd7e14" stroke-width="2" stroke-dasharray="5,3" />
                    <text v-for="(t, i) in chartLabels" :key="'x'+i"
                        :x="i * svgW / (chartLabels.length - 1 || 1)" y="220"
                        text-anchor="middle" font-size="11" fill="#666">{{ t }}</text>
                </svg>
            </div>
            <div class="chart-empty" v-else>
                <p>暂无趋势数据</p>
            </div>
        </div>

        <div class="rank-section">
            <div class="rank-col">
                <h3>页面访问排名</h3>
                <table class="rank-table">
                    <tr><th>#</th><th>页面</th><th>PV</th></tr>
                    <tr v-for="(r, i) in pageRank" :key="i">
                        <td>{{ i + 1 }}</td><td class="rank-path">{{ r.path }}</td><td>{{ r.pv }}</td>
                    </tr>
                    <tr v-if="!pageRank.length"><td colspan="3" class="empty-cell">暂无数据</td></tr>
                </table>
            </div>
            <div class="rank-col">
                <h3>IP访问排名</h3>
                <table class="rank-table">
                    <tr><th>#</th><th>IP</th><th>次数</th></tr>
                    <tr v-for="(r, i) in ipRank" :key="i">
                        <td>{{ i + 1 }}</td><td class="rank-path">{{ r.ip }}</td><td>{{ r.count }}</td>
                    </tr>
                    <tr v-if="!ipRank.length"><td colspan="3" class="empty-cell">暂无数据</td></tr>
                </table>
            </div>
        </div>

        <div class="log-section">
            <h3>访问日志 <span class="log-count">(共 {{ logTotal }} 条)</span></h3>
            <table class="log-table">
                <tr><th>IP</th><th>路径</th><th>时间</th><th>UA</th></tr>
                <tr v-for="log in logs" :key="log.id">
                    <td class="log-ip">{{ log.ip }}</td>
                    <td class="log-path">{{ log.path }}</td>
                    <td class="log-time">{{ formatTime(log.created_at) }}</td>
                    <td class="log-ua" :title="log.user_agent">{{ log.user_agent ? log.user_agent.substring(0, 40) + '...' : '-' }}</td>
                </tr>
                <tr v-if="!logs.length"><td colspan="4" class="empty-cell">暂无日志</td></tr>
            </table>
            <div class="pagination" v-if="logTotal > logLimit">
                <button :disabled="logPage <= 1" @click="logPage--; fetchLogs()">上一页</button>
                <span>{{ logPage }} / {{ Math.ceil(logTotal / logLimit) }}</span>
                <button :disabled="logPage * logLimit >= logTotal" @click="logPage++; fetchLogs()">下一页</button>
            </div>
        </div>
    </div>
</template>

<script setup>
import api from '@/utils/api'
import { onMounted, ref, computed } from 'vue'

const isLoading = ref(true)
const isShow = ref(true)
const loadingTasks = ref(0)

const periods = [
    { key: "today", label: "今日" },
    { key: "yesterday", label: "昨日" },
    { key: "this_week", label: "本周" },
    { key: "this_month", label: "本月" },
    { key: "last_month", label: "上月" }
]

const period = ref("today")
const chartType = ref("pv")
const chartTypes = [
    { key: "pv", label: "PV" },
    { key: "uv", label: "UV" },
    { key: "ip", label: "IP" }
]

const summary = ref({})
const chartData = ref([])
const compareData = ref([])
const pageRank = ref([])
const ipRank = ref([])
const logs = ref([])
const logTotal = ref(0)
const logPage = ref(1)
const logLimit = 15

const svgW = 600
const svgH = 200

const metrics = computed(() => [
    { key: "pv", label: "访问量 PV", value: summary.value.pv || 0, color: "#007bff" },
    { key: "uv", label: "访客数 UV", value: summary.value.uv || 0, color: "#28a745" },
    { key: "ip", label: "IP 数", value: summary.value.ip_count || 0, color: "#6f42c1" },
    { key: "duration", label: "平均时长(s)", value: summary.value.avg_duration || 0, color: "#17a2b8" },
    { key: "bounce", label: "跳出率", value: (summary.value.bounce_rate || 0) + "%", color: "#dc3545" },
    { key: "new", label: "新访客占比", value: (summary.value.new_visitor_rate || 0) + "%", color: "#fd7e14" },
    { key: "online", label: "在线人数", value: summary.value.online || 0, color: "#ffc107" }
])

const chartLabels = computed(() => {
    if (!chartData.value.length) return []
    return chartData.value.map((d, i) => {
        if (period.value === "today") return d.slot + "h"
        return "第" + (d.slot + 1) + "天"
    })
})

const svgMainLine = computed(() => {
    if (!chartData.value.length) return ""
    const vals = chartData.value.map(d => d[chartType.value] || 0)
    const max = Math.max(...vals, 1)
    return vals.map((v, i) => {
        const x = i * svgW / (vals.length - 1 || 1)
        const y = svgH - 30 - (v / max) * (svgH - 50)
        return x + "," + y
    }).join(" ")
})

const svgCompareLine = computed(() => {
    if (!compareData.value.length) return ""
    const mainMax = Math.max(...chartData.value.map(d => d[chartType.value] || 0), 1)
    const vals = compareData.value.map(d => d[chartType.value] || 0)
    return vals.map((v, i) => {
        const x = i * svgW / (vals.length - 1 || 1)
        const y = svgH - 30 - (v / mainMax) * (svgH - 50)
        return x + "," + y
    }).join(" ")
})

async function fetchSummary() {
    try {
        const resp = await api.get("/analytics/summary", { period: period.value })
        if (resp) summary.value = resp
    } catch (e) { console.error("summary error:", e) }
}

async function fetchTrends() {
    try {
        const resp = await api.get("/analytics/trends", { period: period.value, granularity: "hour" })
        if (resp) {
            chartData.value = resp.current || []
            compareData.value = resp.compare || []
        }
    } catch (e) { console.error("trends error:", e) }
}

async function fetchRankings() {
    try {
        const pp = await api.get("/analytics/pages", { period: period.value, limit: 10 })
        if (pp) pageRank.value = pp
        const ip = await api.get("/analytics/ips", { period: period.value, limit: 10 })
        if (ip) ipRank.value = ip
    } catch (e) { console.error("rankings error:", e) }
}

async function fetchLogs() {
    try {
        const resp = await api.get("/analytics/logs", { page: logPage.value, limit: logLimit })
        if (resp) {
            logs.value = resp.logs || []
            logTotal.value = resp.total || 0
        }
    } catch (e) { console.error("logs error:", e) }
}

async function switchPeriod(p) {
    period.value = p
    logPage.value = 1
    await fetchSummary()
    await fetchTrends()
    await fetchRankings()
    await fetchLogs()
}

function formatTime(ts) {
    if (!ts) return "-"
    const d = new Date(ts * 1000)
    return d.toLocaleString("zh-CN", { hour12: false })
}

onMounted(async () => {
    isLoading.value = true
    api.get("/analytics/track", { path: "/admin/data" }).catch(() => {})
    await fetchSummary()
    await fetchTrends()
    await fetchRankings()
    await fetchLogs()
    isLoading.value = false
})
</script>

<style scoped>
.data-container {
    padding: 20px;
    max-width: 1700px;
    margin: 0 auto;
}
.header h1 { font-size: 35px; color: black; margin: 0 0 20px 0; }
.period-tabs { display: flex; gap: 8px; margin-bottom: 20px; }
.period-btn {
    padding: 8px 20px; border-radius: 6px; font-size: 14px;
    cursor: pointer; border: 1px solid var(--primary-grey_4);
    background: white; color: var(--primary-grey_1); transition: 0.3s;
}
.period-btn.active { background: var(--primary-blue_2); color: white; border-color: var(--primary-blue_2); }
.period-btn:hover:not(.active) { background: var(--primary-grey_6); }

.metric-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 16px; margin-bottom: 24px;
}
.metric-card {
    background: white; border-radius: 10px; padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
    text-align: center;
}
.metric-label { font-size: 14px; color: var(--primary-grey_3); margin-bottom: 8px; }
.metric-value { font-size: 28px; font-weight: 700; }
.metric-sub { font-size: 12px; color: var(--primary-grey_3); margin-top: 4px; }

.chart-section {
    background: white; border-radius: 10px; padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
    margin-bottom: 24px;
}
.chart-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.chart-tabs { display: flex; gap: 6px; }
.chart-tab {
    padding: 6px 16px; border-radius: 4px; font-size: 13px; cursor: pointer;
    border: 1px solid var(--primary-grey_4); background: white; color: var(--primary-grey_1);
}
.chart-tab.active { background: var(--primary-blue_2); color: white; border-color: var(--primary-blue_2); }
.chart-legend { display: flex; gap: 12px; font-size: 12px; color: #666; }
.legend-line::before { content: ""; display: inline-block; width: 20px; height: 2px; margin-right: 4px; vertical-align: middle; }
.legend-line.solid::before { background: #007bff; }
.legend-line.dashed::before { background: #fd7e14; }
.chart-svg { width: 100%; height: 200px; }
.chart-empty { text-align: center; padding: 60px 20px; color: var(--primary-grey_3); }

.rank-section {
    display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px;
}
.rank-col {
    background: white; border-radius: 10px; padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
}
.rank-col h3 { font-size: 16px; color: var(--primary-blue_1); margin: 0 0 12px 0; }
.rank-table, .log-table { width: 100%; border-collapse: collapse; font-size: 14px; }
.rank-table th, .log-table th {
    text-align: left; padding: 8px 12px; background: var(--primary-grey_7);
    border-bottom: 2px solid var(--primary-grey_5); font-weight: 600; color: var(--primary-grey_2);
}
.rank-table td, .log-table td { padding: 8px 12px; border-bottom: 1px solid var(--primary-grey_6); }
.rank-table tr:hover, .log-table tr:hover { background: var(--primary-grey_7); }
.rank-path { max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.empty-cell { text-align: center; color: var(--primary-grey_3); padding: 30px !important; }

.log-section {
    background: white; border-radius: 10px; padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
}
.log-section h3 { font-size: 16px; color: var(--primary-blue_1); margin: 0 0 12px 0; }
.log-count { font-size: 13px; color: var(--primary-grey_3); font-weight: 400; }
.log-ip { font-family: monospace; }
.log-path { max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.log-time { white-space: nowrap; }
.log-ua { max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; cursor: help; font-size: 12px; color: var(--primary-grey_3); }

.pagination { display: flex; align-items: center; justify-content: center; gap: 12px; margin-top: 16px; }
.pagination button {
    padding: 6px 16px; border-radius: 4px; font-size: 13px; cursor: pointer;
    border: 1px solid var(--primary-grey_4); background: white; color: var(--primary-grey_1);
}
.pagination button:disabled { opacity: 0.5; cursor: not-allowed; }
.pagination button:hover:not(:disabled) { background: var(--primary-grey_6); }
.pagination span { font-size: 13px; color: var(--primary-grey_2); }
.loading { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; }
.circle { width: 50px; height: 50px; }
</style>
