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
                <div class="chart-wrapper">
                    <div class="chart-yaxis" style="position:relative;width:36px;flex-shrink:0">
                        <div v-for="(tick, ti) in yTicks" :key="'y'+ti"
                             class="y-tick" :style="{ top: ((svgH - 30 - (tick.label / Math.max(...chartData.map(d=>d[chartType]||0),1)) * (svgH - 50)) / svgH * 100) + '%' }">
                            <span class="y-label" style="font-size:10px;color:#888">{{ tick.label }}</span>
                        </div>
                    </div>
                    <svg :viewBox="'0 0 ' + svgW + ' ' + svgH" class="chart-svg" preserveAspectRatio="none" style="flex:1;height:200px">
                        <line v-for="(tick, ti) in yTicks" :key="'y'+ti"
                            :x1="0" :y1="tick.y" :x2="svgW" :y2="tick.y"
                            stroke="#e8e8e8" stroke-width="1" stroke-dasharray="3,3" />
                        <line x1="0" y1="170" x2="600" y2="170" stroke="#ccc" stroke-width="1" />
                        <polyline :points="svgMainLine" fill="none" stroke="#007bff" stroke-width="2" />
                        <polyline v-if="svgCompareLine" :points="svgCompareLine" fill="none" stroke="#fd7e14" stroke-width="2" stroke-dasharray="5,3" />
                    </svg>
                </div>
            <div class="chart-xaxis">
                <span v-for="(t, i) in chartLabels" :key="'x'+i" class="x-label">{{ t }}</span>
            </div>
            </div>
            <div class="chart-empty" v-else>
                <p>暂无趋势数据</p>
            </div>
        </div>

        <!-- 页面访问排名 - 柱状图 -->
        <div class="page-bar-section">
            <h3>页面访问排名</h3>
            <div class="page-bar-chart" v-if="pageRank.length">
                <div class="bar-row" v-for="(r, i) in pageRank" :key="i">
                    <span class="bar-label">{{ i+1 }}. {{ r.path }}</span>
                    <div class="bar-track">
                        <div class="bar-fill" :style="{ width: (r.pv / maxPagePv * 100) + '%', background: barColors[i % barColors.length] }">
                        <span class="bar-value">{{ r.pv }}</span>
                    </div>
                        </div>
                </div>
            </div>
            <div class="chart-empty" v-else><p>暂无数据</p></div>
        </div>

        <div class="rank-section">
            <div class="rank-col">
                <h3>用户访问排名</h3>
                <table class="rank-table">
                    <tr><th>#</th><th>用户</th><th>次数</th></tr>
                    <tr v-for="(r, i) in userRank" :key="i">
                        <td>{{ i + 1 }}</td><td class="rank-path">{{ r.username || r.user_id }}</td><td>{{ r.count }}</td>
                    </tr>
                    <tr v-if="!userRank.length"><td colspan="3" class="empty-cell">暂无数据</td></tr>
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
            <h3>访问日志 <span class="log-count">(共 {{ logTotal }} 条)</span>
                <button class="export-btn" @click="exportLogs">导出 TXT</button>
            </h3>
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
const userRank = ref([])
const logs = ref([])
const logTotal = ref(0)
const logPage = ref(1)
const logLimit = 15

const svgW = 600
const barColors = ["#007bff", "#28a745", "#fd7e14", "#dc3545", "#6f42c1", "#17a2b8", "#ffc107", "#e83e8c", "#20c997", "#6610f2"]
const maxPagePv = computed(() => Math.max(...pageRank.value.map(r => r.pv), 1))
const svgH = 200

const yTicks = computed(() => {
    if (!chartData.value.length) return []
    const vals = chartData.value.map(d => d[chartType.value] || 0)
    const max = Math.max(...vals, 1)
    const step = Math.ceil(max / 4)
    const ticks = []
    for (let v = 0; v <= max; v += step) {
        ticks.push({
            label: v,
            y: svgH - 30 - (v / max) * (svgH - 50)
        })
    }
    return ticks
})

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
    const now = Date.now()
    const todayStart = new Date()
    todayStart.setHours(0, 0, 0, 0)
    const todayTs = Math.floor(todayStart.getTime() / 1000)
    return chartData.value.map((d, i) => {
        const slotSec = d.slot * (period.value === "today" ? 3600 : 86400)
        const ts = (todayTs + slotSec) * 1000
        const dt = new Date(ts)
        if (period.value === "today") {
            return String(dt.getHours()).padStart(2, "0") + ":00"
        }
        return (dt.getMonth() + 1) + "/" + dt.getDate()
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

async function fetchUserRanking() {
    try {
        const resp = await api.get("/analytics/users", { period: period.value, limit: 10 })
        if (resp) userRank.value = resp
    } catch (e) { console.error("user ranking error:", e) }
}

function exportLogs() {
    try {
        const rows = logs.value.map(log => `${log.ip}\t${log.path}\t${formatTime(log.created_at)}\t${log.user_agent || '-'}`)
        const text = `IP\t路径\t时间\tUA\n${rows.join('\n')}`
        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url; a.download = `访问日志_${new Date().toLocaleDateString('zh-CN').replace(/\//g, '-')}.txt`
        a.click()
        URL.revokeObjectURL(url)
    } catch (e) { console.error("export error:", e) }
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
    await fetchUserRanking()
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
    await fetchUserRanking()
    await fetchLogs()
    isLoading.value = false
})
</script>

<style scoped>
.data-container {
    padding: 0 2px;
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
    background: white; border-radius: 10px; padding: 0 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
    text-align: center;
}
.metric-label { font-size: 14px; color: var(--primary-grey_3); margin-bottom: 8px; }
.metric-value { font-size: 28px; font-weight: 700; }
.metric-sub { font-size: 12px; color: var(--primary-grey_3); margin-top: 4px; }

.chart-section {
    background: white; border-radius: 10px; padding: 0 24px;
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
    background: white; border-radius: 10px; padding: 0 24px;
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
    background: white; border-radius: 10px; padding: 0 24px;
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

/* === 新增页面样式 - 不修改原有 CSS === */
.page-bar-section {
    background: white; border-radius: 10px; padding: 0 24px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06); border: 1px solid var(--primary-grey_6);
    margin-bottom: 24px;
}
.page-bar-section h3 { font-size: 16px; color: var(--primary-blue_1); margin: 0 0 16px 0; }
.bar-row { display: flex; align-items: center; margin-bottom: 8px; font-size: 13px; }
.bar-label { width: 260px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex-shrink: 0; }
.bar-track { flex: 1; height: 22px; background: var(--primary-grey_7); border-radius: 4px; position: relative; overflow: visible; }
.bar-fill { height: 100%; border-radius: 4px; transition: width 0.4s; position: relative; overflow: visible; }
.bar-value { position: absolute; right: 4px; top: 2px; font-size: 11px; color: #fff; font-weight: 600; text-shadow: 0 0 2px rgba(0,0,0,0.5); }
.export-btn {
    float: right; padding: 4px 12px; border-radius: 4px; font-size: 12px;
    cursor: pointer; border: 1px solid var(--primary-grey_4); background: white; color: var(--primary-grey_1);
    margin-left: 8px; font-weight: normal;
}
.export-btn:hover { background: var(--primary-grey_6); }

.chart-wrapper { display: flex; align-items: stretch; gap: 4px; margin-top: -20px; }
.chart-yaxis { position: relative; width: 36px; flex-shrink: 0; }
.y-tick { position: absolute; left: 0; right: 0; transform: translateY(-50%); }
.y-label { font-size: 10px; color: #888; position: absolute; right: 4px; top: 0; transform: translateY(-50%); }
.chart-svg { flex: 1; height: 200px; display: block; }
.chart-xaxis { display: flex; justify-content: space-between; padding: 0 4px; }
.x-label { font-size: 10px; color: #666; flex: 1; text-align: center; }


</style>



