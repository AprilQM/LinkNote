"""
小链智能桌面助手 - 主程序
整合所有模块，实现完整功能
"""

import time
import machine
import _thread

from modules import (
    config,
    wifi,
    http_client,
    ntp_client,
    web_server,
    es8311,
    qr_generator,
    audio_player,
    message_poller,
    gesture_controller,
    display_manager
)


class LinkNoteApp:
    """小链应用主类"""
    
    def __init__(self):
        """初始化应用"""
        print("=" * 50)
        print("🚀 小链智能桌面助手 - 启动中...")
        print("=" * 50)
        
        # 初始化配置
        self.config = config.get_config()
        self.config.load()
        
        # 初始化模块
        self.wifi = None
        self.ntp_client = None
        self.audio_player = None
        self.message_poller = None
        self.gesture_controller = None
        self.display_manager = None
        self.web_server = None
        
        # 运行状态
        self.running = False
        self.mode = 'normal'  # 'normal' 或 'config'
    
    def init(self):
        """初始化所有模块"""
        try:
            # 4. 检查配置状态（先检查，决定初始化哪些模块）
            print("\n⚙️  检查配置状态...")
            if not self.config.is_configured():
                print("⚠️  设备未配置，进入配置模式")
                self.mode = 'config'
                # 配置模式：只初始化显示屏和AP，不初始化音频和手势控制
                return self._init_config_mode()
            else:
                print("✅ 设备已配置，进入正常模式")
                self.mode = 'normal'
                # 正常模式：初始化所有模块
                return self._init_normal_mode()

        except Exception as e:
            print(f"\n❌ 初始化失败: {e}")
            return False

    def _init_config_mode(self):
        """初始化配置模式需要的模块（最小资源）"""
        try:
            print("\n📱 初始化显示屏...")
            self.display_manager = display_manager.get_display_manager(config_mode=True)
            if not self.display_manager.init():
                print("❌ 显示屏初始化失败")
                return False

            # 配置模式不初始化音频和手势控制，节省资源
            print("⚠️  配置模式：音频和手势控制已禁用以节省资源")

            print("\n✅ 配置模式初始化成功")
            return True
        except Exception as e:
            print(f"\n❌ 配置模式初始化失败: {e}")
            return False

    def _init_normal_mode(self):
        """初始化正常模式需要的模块（完整功能）"""
        try:
            # 1. 初始化显示屏
            print("\n📱 初始化显示屏...")
            self.display_manager = display_manager.get_display_manager()
            if not self.display_manager.init():
                print("❌ 显示屏初始化失败")
                return False

            # 2. 初始化音频
            print("\n🔊 初始化音频...")
            self.audio_player = audio_player.get_audio_player()
            if not self.audio_player.init():
                print("❌ 音频初始化失败")
                return False

            # 3. 初始化手势控制
            print("\n👋 初始化手势控制...")
            self.gesture_controller = gesture_controller.get_gesture_controller()
            if not self.gesture_controller.init():
                print("❌ 手势控制初始化失败")
                return False

            # 5. 初始化WiFi
            print("\n📡 初始化WiFi...")
            self.wifi = wifi.get_wifi()
            wifi_connected = self.wifi.connect()
            if not wifi_connected:
                print("❌ WiFi连接失败，继续运行（部分功能不可用）")

            # 6. 初始化NTP客户端
            print("\n🕐 初始化NTP客户端...")
            try:
                self.ntp_client = ntp_client.get_ntp_client()
                if not self.ntp_client.sync():
                    print("⚠️  NTP时间同步失败，继续运行")
            except Exception as e:
                print(f"⚠️  NTP客户端初始化失败: {e}，继续运行")

            # 7. 初始化消息轮询
            print("\n📨 初始化消息轮询...")
            try:
                self.message_poller = message_poller.get_message_poller()
                self.message_poller.set_callback(self.on_new_messages)
            except Exception as e:
                print(f"⚠️  消息轮询初始化失败: {e}，继续运行")

            print("\n✅ 正常模式初始化成功")
            return True
        except Exception as e:
            print(f"\n❌ 正常模式初始化失败: {e}")
            import sys
            sys.print_exception(e)
            return False
    
    def run(self):
        """运行主程序"""
        try:
            self.running = True
            
            if self.mode == 'config':
                self.run_config_mode()
            else:
                self.run_normal_mode()
                
        except Exception as e:
            print(f"❌ 运行错误: {e}")
            self.running = False
    
    def run_normal_mode(self):
        """运行正常模式"""
        print("\n🎯 进入正常模式")

        # 不启动自动轮询，改为按需轮询
        print("⚠️  自动轮询已禁用，仅在消息列表界面轮询")

        # 启动手势检测
        self.gesture_controller.start()

        # 显示时间界面
        self.display_manager.show_time_screen()

        # 记录上次轮询时间
        self._last_poll_screen = None

        # 主循环
        last_time_check = time.time()
        while self.running:
            try:
                # 检测手势
                result = self.gesture_controller.detect()

                # 获取当前界面
                current_screen = self.display_manager.get_current_screen()

                # 每秒检测一次时间
                current_time = time.time()
                if current_time - last_time_check >= 1.0:
                    last_time_check = current_time
                    # 更新时间显示（内部会判断是否需要刷新）
                    if current_screen == display_manager.SCREEN_TIME:
                        self.display_manager.update_time()

                # 消息列表界面的轮询逻辑
                if current_screen == display_manager.SCREEN_MESSAGE:
                    if self._last_poll_screen != display_manager.SCREEN_MESSAGE:
                        print("📨 进入消息列表界面，开始轮询")
                        self._last_poll_screen = display_manager.SCREEN_MESSAGE
                        # 立即轮询一次
                        self.message_poller.poll_once()
                    else:
                        # 每5秒轮询一次
                        poll_time = self.message_poller._last_poll or 0
                        if current_time - poll_time >= 5:
                            self.message_poller.poll_once()
                else:
                    self._last_poll_screen = None

                # 短暂延迟
                time.sleep_ms(200)

            except Exception as e:
                print(f"⚠️  主循环错误: {e}")
                import sys
                sys.print_exception(e)
                time.sleep(1)
    
    def run_config_mode(self):
        """运行配置模式"""
        print("\n⚙️  进入配置模式")

        # 启动AP模式
        self.wifi = wifi.get_wifi()
        self.wifi.start_ap()

        # 显示二维码界面
        self.display_manager.show_qrcode_screen()

        # 尝试启动Web服务器
        try:
            self.web_server = web_server.get_web_server()
            _thread.start_new_thread(self.web_server.start, ())
            print("✅ Web服务器启动线程已创建")
        except Exception as e:
            print(f"❌ Web服务器启动失败: {e}")
            print("⚠️  配置功能不可用")
            self.web_server = None

        # 主循环 - 等待配置
        while self.running:
            try:
                # 检查是否已完成配置
                if self.config.is_configured():
                    print("✅ 配置完成，重启设备...")
                    time.sleep(2)
                    machine.reset()

                # 短暂延迟
                time.sleep(1)

            except Exception as e:
                print(f"⚠️  配置循环错误: {e}")
                time.sleep(1)

    def on_left_tilt(self):
        """左倾回调（已移至display_manager中设置）"""
        pass

    def on_right_tilt(self):
        """右倾回调（已移至display_manager中设置）"""
        pass
    
    def on_new_messages(self, messages):
        """新消息回调"""
        print(f"🔔 收到 {len(messages)} 条新消息")
        
        # 更新消息列表
        self.display_manager.set_messages(messages)
    
    def stop(self):
        """停止应用"""
        print("\n🛑 正在停止应用...")
        
        self.running = False
        
        # 停止各模块
        if self.message_poller:
            self.message_poller.stop()
        
        if self.gesture_controller:
            self.gesture_controller.stop()
        
        if self.web_server:
            self.web_server.stop()
        
        if self.wifi:
            self.wifi.disconnect()
            self.wifi.stop_ap()
        
        if self.audio_player:
            self.audio_player.deinit()
        
        print("✅ 应用已停止")


def main():
    """主函数"""
    # 创建应用实例
    app = LinkNoteApp()
    
    # 初始化
    if not app.init():
        print("❌ 应用初始化失败")
        return
    
    # 运行
    app.run()


if __name__ == "__main__":
    main()