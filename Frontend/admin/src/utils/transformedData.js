    // utils/transform.js
export function transformSourceData(sourceList) {
  const currentTimestamp = Math.floor(Date.now() / 1000); // 当前 Unix 时间戳

  return sourceList.map(item => {
    // 处理 authorAvatar 的 URL 参数，统一为 ?max_size=64
    let avatarUrl = item.authorAvatar || '';
    if (avatarUrl.includes('?max_size_kb=')) {
      avatarUrl = avatarUrl.replace('?max_size_kb=', '?max_size=');
    }

    // 构建 author 对象
    const author = {
      id: null, // 源数据没有作者 id，可设为 null 或根据业务补充
      username: item.author || '',
      avatar: avatarUrl,
    };

    // 构建 content 对象
    const coverUuid = item.cover || '';
    const contentCover = coverUuid
      ? `/api/file/compressed/${coverUuid}?max_size=128`
      : '';

    const content = {
      title: item.title || '',
      cover: contentCover,
    };

    // 返回目标格式对象
    return {
      postId: item.id,
      time: currentTimestamp,
      author,
      content,
    };
  });
}