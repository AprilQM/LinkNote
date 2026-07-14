# cores/snowflake.py
import time
import threading


def _current_millis() -> int:
    return int(time.time() * 1000)


class TypedSnowflakeIDGenerator:
    def __init__(self, type_id: int = 0):
        """
        初始化带类型的精简雪花ID生成器
        :param type_id: ID 类型 (0 ~ 31)
        """
        if not (0 <= type_id < 32):
            raise ValueError("type_id must be between 0 and 31")

        self.type_id = type_id

        # 位分配
        self.sequence_bits = 7  # 每毫秒 128 个 ID (0-127)
        self.type_id_bits = 5  # 32 种类型 (0-31)
        self.max_sequence = (1 << self.sequence_bits) - 1  # 127

        self.type_id_shift = self.sequence_bits
        self.timestamp_left_shift = self.sequence_bits + self.type_id_bits  # 7 + 5 = 12

        # 起始时间戳：2024-01-01 00:00:00 UTC (毫秒)
        self.epoch = 1704067200000

        self.sequence = 0
        self.last_timestamp = -1
        self.lock = threading.Lock()

    def generate_id(self) -> int:
        with self.lock:
            timestamp = _current_millis()

            if timestamp < self.last_timestamp:
                raise RuntimeError("Clock moved backwards. Refusing to generate id.")

            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & self.max_sequence
                if self.sequence == 0:
                    # 序列号用完，等待下一毫秒
                    while timestamp <= self.last_timestamp:
                        timestamp = _current_millis()
            else:
                self.sequence = 0

            self.last_timestamp = timestamp

            return (
                    ((timestamp - self.epoch) << self.timestamp_left_shift)
                    | (self.type_id << self.type_id_shift)
                    | self.sequence
            )


# === 类型常量定义 ===
USER_ID_TYPE = 1  # 用户
TAG_ID_TYPE = 2  # 标签
CHAT_ID_TYPE = 3  # 聊天会话
CHAT_MESSAGE_ID_TYPE = 4  # 聊天消息
POST_ID_TYPE = 5  # 帖子
GROUP_ID_TYPE = 6  # 组
COMMENT_ID_TYPE = 7  # 评论
FILE_ID_TYPE = 8  # 文件
NOTIFICATION_ID_TYPE = 9  # 通知

# === 预创建生成器===
user_id_gen = TypedSnowflakeIDGenerator(type_id=USER_ID_TYPE)
tag_id_gen = TypedSnowflakeIDGenerator(type_id=TAG_ID_TYPE)
chat_id_gen = TypedSnowflakeIDGenerator(type_id=CHAT_ID_TYPE)
chat_message_id_gen = TypedSnowflakeIDGenerator(type_id=CHAT_MESSAGE_ID_TYPE)
post_id_gen = TypedSnowflakeIDGenerator(type_id=POST_ID_TYPE)
group_id_gen = TypedSnowflakeIDGenerator(type_id=GROUP_ID_TYPE)
comment_id_gen = TypedSnowflakeIDGenerator(type_id=COMMENT_ID_TYPE)
file_id_gen = TypedSnowflakeIDGenerator(type_id=FILE_ID_TYPE)
notification_id_gen = TypedSnowflakeIDGenerator(type_id=NOTIFICATION_ID_TYPE)


# === 便捷函数 ===
def generate_user_id() -> int:
    return user_id_gen.generate_id()


def generate_tag_id() -> int:
    return tag_id_gen.generate_id()


def generate_chat_id() -> int:
    return chat_id_gen.generate_id()


def generate_chat_message_id() -> int:
    return chat_message_id_gen.generate_id()


def generate_post_id() -> int:
    return post_id_gen.generate_id()


def generate_group_id() -> int:
    return group_id_gen.generate_id()


def generate_comment_id() -> int:
    return comment_id_gen.generate_id()


def generate_file_id() -> int:
    return file_id_gen.generate_id()


def generate_notification_id() -> int:
    return notification_id_gen.generate_id()


if __name__ == "__main__":
    for i in range(100):
        print(generate_user_id())
