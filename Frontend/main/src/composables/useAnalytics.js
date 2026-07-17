 /**
  * 页面埋点 composable - 追踪页面访问和停留时长
  */
 const TRACK_API = '/api/analytics/track'
 const DURATION_API = '/api/analytics/update-duration'
 
 let pageStartTime = 0
 let currentPath = ''
 let hasTracked = false
 
 function getVisitorId() {
   let vid = localStorage.getItem('visitor_id')
   if (!vid) {
     vid = Date.now().toString(36) + Math.random().toString(36).substring(2, 10)
     localStorage.setItem('visitor_id', vid)
   }
   return vid
 }
 
 async function trackPageView(path) {
   try {
     const vid = getVisitorId()
     pageStartTime = Date.now()
     currentPath = path || window.location.pathname
     hasTracked = true
    const params = new URLSearchParams({
      path: currentPath,
      visitor_id: vid,
      user_agent: navigator.userAgent || '',
      // 可选地附带登录用户ID
referer: document.referrer || ''
    })
     await fetch(`${TRACK_API}?${params.toString()}`, { method: 'GET' }).catch(() => {})
   } catch (e) {}
 }
 
 async function reportDuration() {
   if (!hasTracked || !pageStartTime) return
   const duration = Math.floor((Date.now() - pageStartTime) / 1000)
   if (duration <= 0) return
   try {
     const vid = getVisitorId()
     await fetch(DURATION_API, {
       method: 'POST',
       headers: { 'Content-Type': 'application/json' },
       body: JSON.stringify({ visitor_id: vid, duration: duration, path: currentPath })
     }).catch(() => {})
   } catch (e) {}
   reset()
 }
 
function reset() {
  pageStartTime = 0
  currentPath = ''
  hasTracked = false
}
 
 async function trackWithUser(path) {
   // 先不带 user_id 发送基础埋点
   await trackPageView(path)
   // 如果用户已登录，补发带 user_id 的记录（用 POST 避免重复）
   try {
     const userStr = localStorage.getItem('user')
     if (userStr) {
       const user = JSON.parse(userStr)
       if (user.id) {
         const vid = getVisitorId()
         const params = new URLSearchParams({
           path: path || window.location.pathname,
           visitor_id: vid,
           user_id: user.id,
           user_agent: navigator.userAgent || '',
           referer: document.referrer || ''
         })
         await fetch(`/api/analytics/track?${params.toString()}`, { method: 'GET' }).catch(() => {})
       }
     }
   } catch (e) {}
 }
 
 

export { trackPageView, reportDuration, trackWithUser, getVisitorId }
