<template>
    <div class="loading" v-if="isLoading && isShow">
       <img src="@/assets/loading/loading.svg" class="circle"></img>
    </div>
    <div class="content" v-if="!isLoading">
      
      <div class="user-table">
      <h1>用户组管理</h1>
      <p>
      <vxe-input class='search' v-model="filterName" type="search" placeholder="试试全表搜索" clearable @change="searchEvent"></vxe-input>
      </p>
      <vxe-table
        border
        round
        show-overflow
        class="light-blue-table"
        :row-class-name="rowClassName"
        empty-text="没有更多数据了！"
        size="medium"
        :edit-config="editConfig"
        @edit-activated="editActivatedEvent"    
        @edit-closed="editClosedEvent"      
        :data="displayData">
        <vxe-column type="seq" width="100" title="Id"></vxe-column>
        <vxe-column field="name" title="用户名" :edit-render="{name: 'input', attrs: {placeholder: '请输入'}}">
          <template #default="{ row }">
            <span v-html="highlightCell(row.name)"></span>
          </template>
        </vxe-column>
        <vxe-column field="user_level" title="用户等级" :edit-render="{name: 'input', attrs: {placeholder: '请输入'}}">
          <template #default="{ row }">
            <span v-html="highlightCell(row.user_level)"></span>
          </template>
        </vxe-column>
        <vxe-column field="experience" title="用户经验" :edit-render="{name: 'input', attrs: {placeholder: '请输入'}}">
          <template #default="{ row }">
            <span v-html="highlightCell(row.experience)"></span>
          </template>
        </vxe-column>
        <vxe-column field="slogan" title="个性签名" :edit-render="{name: 'input', attrs: {placeholder: '请输入'}}">
          <template #default="{ row }">
            <span v-html="highlightCell(row.slogan)"></span>
          </template>
        </vxe-column>
        <vxe-column field="create_time" title="注册时间" :edit-render="{name: 'input', attrs: {placeholder: '请输入'}}">
          <template #default="{ row }">
            <span v-html="highlightCell(row.create_time)"></span>
          </template>
        </vxe-column>
        </vxe-table>
      </div>
    </div>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import XEUtils from 'xe-utils';

// 加载状态
const isLoading = ref(true)
const isShow = ref(true)

// 搜索过滤
const filterName = ref('')

// 显示数据（用于表格渲染）
const displayData = ref([])

// 表格数据
const tableData = ref([
  { id: 'SVC-897654', name: '张三', user_level: 1, experience: 128, slogan: '人生如逆旅，我亦是行人', create_time: '2024-03-15 08:23:45' },
  { id: 'SVC-789012', name: '李四', user_level: 2, experience: 567, slogan: '不忘初心，方得始终', create_time: '2023-11-22 14:10:30' },
  { id: 'SVC-654321', name: '王五', user_level: 3, experience: 890, slogan: '保持热爱，奔赴山海', create_time: '2025-01-05 10:05:18' },
  { id: 'SVC-543210', name: '赵六', user_level: 4, experience: 987, slogan: '万事皆可期待', create_time: '2024-07-18 16:40:22' },
  { id: 'SVC-432109', name: '孙七', user_level: 5, experience: 45, slogan: '平安喜乐，万事胜意', create_time: '2024-09-08 09:15:50' },
  { id: 'SVC-321098', name: '周八', user_level: 1, experience: 782, slogan: '心有光芒，必有远方', create_time: '2023-08-12 11:30:15' },
  { id: 'SVC-210987', name: '吴九', user_level: 2, experience: 345, slogan: '知足常乐，简单幸福', create_time: '2024-05-20 17:08:42' },
  { id: 'SVC-109876', name: '郑十', user_level: 3, experience: 678, slogan: '努力成为更好的自己', create_time: '2025-02-10 13:25:33' },
  { id: 'SVC-987654', name: '钱十一', user_level: 4, experience: 231, slogan: '人间值得，未来可期', create_time: '2024-01-30 07:50:10' },
  { id: 'SVC-876543', name: '冯十二', user_level: 5, experience: 899, slogan: '温柔半两，从容一生', create_time: '2023-12-05 19:18:27' },
  { id: 'SVC-765432', name: '陈十三', user_level: 1, experience: 543, slogan: '以梦为马，不负韶华', create_time: '2024-04-17 15:02:48' },
  { id: 'SVC-654320', name: '褚十四', user_level: 2, experience: 765, slogan: '别让遗憾继续，去拥抱惊喜', create_time: '2024-08-25 12:45:12' },
  { id: 'SVC-543209', name: '卫十五', user_level: 3, experience: 89, slogan: '慢慢来，一切都会好的', create_time: '2023-10-19 08:33:55' },
  { id: 'SVC-432098', name: '蒋十六', user_level: 4, experience: 432, slogan: '热爱可抵岁月漫长', create_time: '2025-03-08 14:55:08' },
  { id: 'SVC-320987', name: '沈十七', user_level: 5, experience: 654, slogan: '日子常新，未来不远', create_time: '2024-06-11 10:20:36' },
  { id: 'SVC-209876', name: '韩十八', user_level: 1, experience: 912, slogan: '永远保持对生活的热爱', create_time: '2024-02-14 18:08:19' },
  { id: 'SVC-098765', name: '杨十九', user_level: 2, experience: 321, slogan: '且行且珍惜', create_time: '2023-09-03 11:12:44' },
  { id: 'SVC-987653', name: '朱二十', user_level: 3, experience: 587, slogan: '把温柔和浪漫藏在生活里', create_time: '2024-10-22 16:30:25' },
  { id: 'SVC-876542', name: '秦二十一', user_level: 4, experience: 876, slogan: '心怀浪漫宇宙，也珍惜人间日常', create_time: '2025-01-18 09:45:58' },
  { id: 'SVC-765431', name: '尤二十二', user_level: 5, experience: 219, slogan: '生活是自己的，尽情打扮', create_time: '2024-07-09 13:15:31' },
  { id: 'SVC-654329', name: '许二十三', user_level: 1, experience: 741, slogan: '有趣有盼，不负心中热爱', create_time: '2023-11-08 07:28:40' },
  { id: 'SVC-543218', name: '何二十四', user_level: 2, experience: 528, slogan: '平安顺遂，喜乐无忧', create_time: '2024-04-30 15:50:14' },
  { id: 'SVC-432107', name: '吕二十五', user_level: 3, experience: 954, slogan: '愿日子清透，世事温柔', create_time: '2024-08-15 10:08:22' },
  { id: 'SVC-321096', name: '施二十六', user_level: 4, experience: 418, slogan: '认真生活，就能找到生活藏起来的糖果', create_time: '2025-02-25 19:33:05' },
  { id: 'SVC-210985', name: '张二十七', user_level: 5, experience: 693, slogan: '前路漫漫，亦有灿灿', create_time: '2024-03-05 12:18:47' },
  { id: 'SVC-109874', name: '孔二十八', user_level: 1, experience: 187, slogan: '日子温柔又闪光', create_time: '2023-12-19 08:45:11' },
  { id: 'SVC-987652', name: '曹二十九', user_level: 2, experience: 842, slogan: '所得皆所期，所失皆无碍', create_time: '2024-06-28 17:22:36' },
  { id: 'SVC-876541', name: '严三十', user_level: 3, experience: 379, slogan: '做自己的光，不需要太亮', create_time: '2024-01-12 14:05:49' },
  { id: 'SVC-765430', name: '华三十一', user_level: 4, experience: 715, slogan: '慢品人间烟火色，闲观万事岁月长', create_time: '2023-08-27 09:30:28' },
  { id: 'SVC-654319', name: '金三十二', user_level: 5, experience: 562, slogan: '生活细碎，万物成诗', create_time: '2024-09-14 16:10:17' },
  { id: 'SVC-543208', name: '魏三十三', user_level: 1, experience: 908, slogan: '保持乐观，总会有好事发生', create_time: '2025-01-08 11:55:03' },
  { id: 'SVC-432197', name: '陶三十四', user_level: 2, experience: 284, slogan: '万事顺意，毫无蹉跎', create_time: '2024-05-12 07:18:52' },
  { id: 'SVC-321086', name: '姜三十五', user_level: 3, experience: 836, slogan: '温柔以待，努力生活', create_time: '2024-07-29 18:40:24' },
  { id: 'SVC-210975', name: '谢三十六', user_level: 4, experience: 497, slogan: '人间一趟，积极向上', create_time: '2023-10-05 13:25:41' },
  { id: 'SVC-109864', name: '邹三十七', user_level: 5, experience: 659, slogan: '日子简单，快乐就好', create_time: '2024-02-20 10:02:37' },
  { id: 'SVC-987651', name: '喻三十八', user_level: 1, experience: 143, slogan: '心怀希望，何惧路长', create_time: '2025-03-12 15:38:10' },
  { id: 'SVC-876540', name: '柏三十九', user_level: 2, experience: 785, slogan: '平安喜乐，得偿所愿', create_time: '2024-04-19 08:50:45' },
  { id: 'SVC-765429', name: '水四十', user_level: 3, experience: 519, slogan: '把平凡的日子过的生动些', create_time: '2024-08-07 19:12:29' },
  { id: 'SVC-654318', name: '窦四十一', user_level: 4, experience: 894, slogan: '步履不停，未来可期', create_time: '2023-11-30 12:40:16' },
  { id: 'SVC-543207', name: '章四十二', user_level: 5, experience: 356, slogan: '温柔和浪漫都要藏起来', create_time: '2024-10-08 14:22:57' },
  { id: 'SVC-432196', name: '云四十三', user_level: 1, experience: 728, slogan: '生活明朗，万物可爱', create_time: '2025-02-05 09:08:33' },
  { id: 'SVC-321085', name: '苏四十四', user_level: 2, experience: 481, slogan: '慢慢来，好戏都在烟火里', create_time: '2024-03-22 17:45:09' },
  { id: 'SVC-210974', name: '潘四十五', user_level: 3, experience: 867, slogan: '万事皆有可能，永远别说永远', create_time: '2023-09-18 11:18:21' },
  { id: 'SVC-109863', name: '葛四十六', user_level: 4, experience: 295, slogan: '愿我们都能成为更好的人', create_time: '2024-06-15 08:35:44' },
  { id: 'SVC-987650', name: '奚四十七', user_level: 5, experience: 753, slogan: '日子常新，美好常在', create_time: '2024-01-28 16:05:12' },
  { id: 'SVC-876539', name: '范四十八', user_level: 1, experience: 548, slogan: '保持热爱，一切都会变好', create_time: '2023-12-08 13:50:38' },
  { id: 'SVC-765428', name: '彭四十九', user_level: 2, experience: 916, slogan: '平凡的日子也值得认真对待', create_time: '2024-07-14 10:28:06' },
  { id: 'SVC-654317', name: '郎五十', user_level: 3, experience: 342, slogan: '知足上进，不负野心', create_time: '2025-01-25 18:15:24' },
  { id: 'SVC-543206', name: '鲁五十一', user_level: 4, experience: 689, slogan: '生活有温度，日子有味道', create_time: '2024-05-08 07:40:51' },
  { id: 'SVC-432195', name: '韦五十二', user_level: 5, experience: 214, slogan: '前路浩浩荡荡，万事尽可期待', create_time: '2024-09-25 15:18:39' }
]);

// 原始值存储
const originalValues = ref({})

onMounted(() => {
  const timer = setTimeout(() => {
    isLoading.value = false;
    clearTimeout(timer);
  }, 500);
  // 初始化显示数据
  displayData.value = tableData.value;
});

// 搜索处理函数
const handleSearch = () => {
  const filterVal = String(filterName.value).trim().toLowerCase();
  if (filterVal) {
    const searchProps = ['name', 'user_level', 'experience', 'slogan', 'create_time'];
    const rest = tableData.value.filter(item => 
      searchProps.some(key => String(item[key]).toLowerCase().indexOf(filterVal) > -1)
    );
    displayData.value = rest;
  } else {
    displayData.value = tableData.value;
  }
};

// 高亮格式化函数（用于模板插槽）
const highlightCell = (cellValue) => {
  const filterVal = String(filterName.value).trim();
  if (!filterVal || !cellValue) return cellValue;
  const regex = new RegExp(filterVal, 'gi');
  return String(cellValue).replace(regex, match => `<span class="keyword-highlight">${match}</span>`);
};

// 节流函数,间隔500毫秒触发搜索
const searchEvent = XEUtils.throttle(function () {
  handleSearch();
}, 500, { trailing: true, leading: true });

// 隔行样式
const rowClassName = ({ rowIndex }) => {
  return rowIndex % 2 === 0 ? 'stripe-row' : ''
}

// 编辑配置
const editConfig = ref({
  trigger: 'dblclick',
  mode: 'cell'
})

// 编辑开始时：保存原始值
const editActivatedEvent = ({ row, column }) => {
  console.log('编辑激活', row, column);
  // 为每一行的每个字段保存原始值
  if (!originalValues.value[row.id]) {
    originalValues.value[row.id] = {}
  }
  originalValues.value[row.id][column.field] = row[column.field]
}

// 编辑结束时：获取整行数据和修改内容并打印
const editClosedEvent = ({ row, column }) => {
  const oldValue = originalValues.value[row.id]?.[column.field]
  const newValue = row[column.field]
  
  // 如果值没有变化，直接返回
  if (oldValue === newValue) {
    console.log('值未变化，不记录')
    return
  }
  
  // 1. 打印整行数据
  console.log('📋 整行数据（修改后）:', JSON.parse(JSON.stringify(row)))
  
  // 2. 打印修改详情
  console.log('✏️ 修改详情:', {
    '行ID': row.id,
    '唯一ID':row.service_id,
    '字段标题': column.title,
    '原值': oldValue,
    '新值': newValue,
  })
  
  // 3. 更新tableData中对应的行，以便搜索时能保留修改
  const tableRowIndex = tableData.value.findIndex(item => item.id === row.id)
  if (tableRowIndex > -1) {
    tableData.value[tableRowIndex][column.field] = newValue
  }
  
  // 4. 同时更新displayData中对应的行，以便立即反映更改
  const displayRowIndex = displayData.value.findIndex(item => item.id === row.id)
  if (displayRowIndex > -1) {
    displayData.value[displayRowIndex][column.field] = newValue
  }
  
  // 5. 清理原始值存储（可选）
  delete originalValues.value[row.id]?.[column.field]
  
  // 6. 如果需要，可以在这里发送到后端API
  // sendToBackend(row, column.field, oldValue, newValue)
}

// （可选）如果需要发送到后端API
// const sendToBackend = (row, field, oldValue, newValue) => {
//   fetch('/api/update-user', {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify({
//       id: row.id,
//       field: field,
//       oldValue: oldValue,
//       newValue: newValue,
//       fullRowData: row
//     })
//   }).then(response => response.json())
//     .then(data => console.log('保存成功:', data))
//     .catch(error => console.error('保存失败:', error))
// }


</script>



<style scoped>
    .loading{
        width: 100%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .circle{
        width: 50px;
        height: 50px;
    }

    ::v-deep(.light-blue-table .vxe-header--column) {
    background-color: #81b1f9 !important;

    }

    ::v-deep(.stripe-row) {
      background-color: var(--primary-blue_6) !important;
    }
    .user-table{
      position: relative;
      height: 80%;
      width: 100%;
      max-width: 100%;
      box-sizing: border-box;
      overflow-x: hidden;
      padding-right: 0;
    }
    
    .user-table h1, .user-table p {
      width: 100%;
      max-width: 100%;
      overflow-x: hidden;
    }
    .keyword-highlight {
      color: #000;
      background-color: yellow;
    }
    .search{
      width: 100%;
      max-width: 500px;
      height: 40px;
      cursor: default;
      user-select: none; /* 禁止选中文字 */
      outline: none; 
      box-sizing: border-box;
    }
    .light-blue-table{
      cursor: default;
      user-select: none; /* 禁止选中文字 */
      outline: none; 
      transition: 0.5s;
    }
    
    ::v-deep(.vxe-table--render-wrapper) {
      overflow-x: hidden !important;
      max-width: 100% !important;
      width: 100% !important;
    }
    
    ::v-deep(.vxe-table--body-wrapper) {
      overflow-x: hidden !important;
      max-width: 100% !important;
      width: 100% !important;
    }
    
    ::v-deep(.vxe-table) {
      max-width: 100% !important;
      width: 100% !important;
      table-layout: auto !important;
    }
    
    ::v-deep(.vxe-table--border-line) {
      width: 100% !important;
    }
    
    ::v-deep(.vxe-column) {
      max-width: 100% !important;
    }
    
    ::v-deep(.vxe-cell) {
      max-width: 100% !important;
      overflow: hidden !important;
      text-overflow: ellipsis !important;
    }
    
    ::v-deep(.vxe-header--column) {
      max-width: 100% !important;
      overflow: hidden !important;
    }
    
    .content {
      overflow-x: hidden;
      width: 100%;
      box-sizing: border-box;
    }
</style>
