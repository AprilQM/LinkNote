"""
消息轮询模块
定时从服务器获取消息并处理
"""

import time
import ujson
from . import http_client, audio_player, config


class MessagePoller:
    """消息轮询器类"""
    
    def __init__(self, cfg=None):
        """初始化消息轮询器
        
        Args:
            cfg: 配置实例，如果为None则使用全局配置
        """
        self.config = cfg if cfg else config.get_config()
        self.http_client = http_client.get_http_client(cfg)
        self.audio_player = audio_player.get_audio_player(cfg)
        self._running = False
        self._interval = 60  # 默认轮询间隔60秒
        self._messages = []
        self._new_messages = []
        self._last_poll = time.time()  # 初始化_last_poll时间
        self._poll_count = 0
        self._callback = None
    
    def set_callback(self, callback):
        """设置新消息回调函数
        
        Args:
            callback: 回调函数，接收messages参数
        """
        self._callback = callback
    
    def set_interval(self, interval):
        """设置轮询间隔
        
        Args:
            interval: 轮询间隔（秒）
        """
        self._interval = interval
        print(f"✅ 轮询间隔设置为: {interval}秒")
    
    def start(self):
        """启动消息轮询"""
        if self._running:
            print("⚠️  消息轮询已在运行")
            return
        
        self._running = True
        print("📨 消息轮询已启动")

    def poll_once(self):
        """手动触发单次轮询"""
        print("📨 触发单次消息轮询")
        self.poll()
        
        # 从配置读取轮询间隔
        self._interval = self.config.get('server.poll_interval', 60)
        
        # 开始轮询循环
        self._poll_loop()
    
    def stop(self):
        """停止消息轮询"""
        self._running = False
        print("📨 消息轮询已停止")
    
    def _poll_loop(self):
        """轮询循环"""
        while self._running:
            try:
                # 执行轮询
                self.poll()
                
                # 等待下一次轮询
                time.sleep(self._interval)
                
            except Exception as e:
                print(f"⚠️  轮询循环错误: {e}")
                time.sleep(self._interval)
    
    def poll(self):
        """执行一次消息轮询
        
        Returns:
            bool: 轮询是否成功
        """
        try:
            print("📨 正在轮询消息...")
            
            # 发送请求到服务器
            result = self.http_client.get_from_server('/api/esp/message/list')
            
            if not result['success']:
                print(f"❌ 消息轮询失败: {result.get('error', 'Unknown error')}")
                return False
            
            # 解析消息数据
            data = result.get('data', {})
            notifications = data.get('notifications', [])  # 新API使用notifications字段
            
            # 转换为统一的消息格式
            messages = []
            for notif in notifications:
                messages.append({
                    'id': notif.get('id'),
                    'title': notif.get('title', ''),
                    'content': notif.get('content', ''),
                    'priority': notif.get('priority', 0),
                    'is_read': notif.get('is_read', False),
                    'created_at': notif.get('created_at', 0)
                })
            
            self._poll_count += 1
            self._last_poll = time.time()
            
            print(f"✅ 轮询成功，收到 {len(messages)} 条消息")
            
            # 检查新消息
            new_messages = self._check_new_messages(messages)
            
            if new_messages:
                print(f"🔔 发现 {len(new_messages)} 条新消息")
                self._new_messages = new_messages
                
                # 播放提示音
                self.audio_player.play_message_alert()
                
                # 调用回调函数
                if self._callback:
                    self._callback(new_messages)
            
            # 更新消息列表
            self._messages = messages
            
            return True
            
        except Exception as e:
            print(f"❌ 消息轮询失败: {e}")
            return False
    
    def _check_new_messages(self, messages):
        """检查新消息
        
        Args:
            messages: 消息列表
        
        Returns:
            list: 新消息列表
        """
        new_messages = []
        
        # 获取现有消息ID列表
        existing_ids = set()
        for msg in self._messages:
            if 'id' in msg:
                existing_ids.add(msg['id'])
        
        # 检查新消息
        for msg in messages:
            if 'id' in msg and msg['id'] not in existing_ids:
                new_messages.append(msg)
        
        return new_messages
    
    def get_messages(self):
        """获取当前消息列表
        
        Returns:
            list: 消息列表
        """
        return self._messages.copy()
    
    def get_new_messages(self):
        """获取新消息列表
        
        Returns:
            list: 新消息列表
        """
        return self._new_messages.copy()
    
    def clear_new_messages(self):
        """清除新消息标记"""
        self._new_messages = []
    
    def get_message_by_id(self, msg_id):
        """根据ID获取消息
        
        Args:
            msg_id: 消息ID
        
        Returns:
            dict: 消息对象，未找到返回None
        """
        for msg in self._messages:
            if msg.get('id') == msg_id:
                return msg
        return None
    
    def mark_as_read(self, msg_id):
        """标记消息为已读
        
        Args:
            msg_id: 消息ID
        
        Returns:
            bool: 标记是否成功
        """
        try:
            # 发送标记已读请求
            result = self.http_client.post_to_server('/api/esp/read', {'id': msg_id})
            
            if result['success']:
                print(f"✅ 消息已标记为已读: {msg_id}")
                return True
            else:
                print(f"❌ 标记已读失败: {result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ 标记已读失败: {e}")
            return False
    
    def get_poll_count(self):
        """获取轮询次数
        
        Returns:
            int: 轮询次数
        """
        return self._poll_count
    
    def get_last_poll_time(self):
        """获取上次轮询时间
        
        Returns:
            int: 上次轮询的Unix时间戳
        """
        return self._last_poll
    
    def is_running(self):
        """检查是否正在运行
        
        Returns:
            bool: 是否正在运行
        """
        return self._running
    
    def get_status(self):
        """获取轮询器状态
        
        Returns:
            dict: 状态信息
        """
        return {
            'running': self._running,
            'interval': self._interval,
            'poll_count': self._poll_count,
            'last_poll': self._last_poll,
            'message_count': len(self._messages),
            'new_message_count': len(self._new_messages)
        }


# 全局消息轮询器实例
_message_poller = None


def get_message_poller(cfg=None):
    """获取全局消息轮询器实例
    
    Args:
        cfg: 配置实例
    
    Returns:
        MessagePoller: 消息轮询器实例
    """
    global _message_poller
    if _message_poller is None:
        _message_poller = MessagePoller(cfg)
    return _message_poller