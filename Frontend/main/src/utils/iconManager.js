// 图标字体管理器
const loadedIconFonts = new Map()
const persistentIconFonts = new Set(['navigation', 'tip']) // 这些图标字体不会被清理

export function loadIconFont(name, cssPath, persistent = false) {
    // 如果已经加载过，先删除旧的
    if (loadedIconFonts.has(name)) {
        removeIconFont(name)
    }

    // 如果是持久化的，添加到集合中
    if (persistent) {
        persistentIconFonts.add(name)
    }

    // 创建link元素
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = cssPath
    link.id = `icon-font-${name}`

    // 添加到head
    document.head.appendChild(link)
    loadedIconFonts.set(name, link)
}

export function removeIconFont(name) {
    const link = loadedIconFonts.get(name)
    if (link && !persistentIconFonts.has(name)) {
        document.head.removeChild(link)
        loadedIconFonts.delete(name)
    }
}

export function removeLoadedIconFonts() {
    loadedIconFonts.forEach((link, name) => {
        removeIconFont(name)
    })
}