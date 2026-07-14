# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Backend (FastAPI)
```bash
# Activate virtual environment
source Backend/.venv/Scripts/activate

# Start dev server (auto-reload)
uvicorn main:socket_app --reload --host 0.0.0.0 --port 8080

# Run all tests
cd Backend && python -m pytest app/test/

# Run a single test
cd Backend && python -m pytest app/test/test_file_util.py -v

# Run tests with print output visible
cd Backend && python -m pytest app/test/ -v -s
```

### Frontend (Vue 3 + Vite)
```bash
# Main frontend - dev
cd Frontend/main && npm run dev

# Main frontend - build
cd Frontend/main && npm run build

# Admin panel - dev
cd Frontend/admin && npm run dev

# Admin panel - build
cd Frontend/admin && npm run build
```

### ESP32-C3 (MicroPython)
```bash
# Upload all code to ESP32-C3
cd Esp/code && python upload_batch.py

# Upload modified files only
cd Esp/code && python upload_remaining.py

# Upload resources (fonts, audio, config page)
cd Esp/code && python upload_res.py

# Run hardware diagnostics
cd Esp/code/test && python hardware_comprehensive_check.py

# Run tests via serial
cd Esp/code/test && python upload_to_com9.py <test_script>.py
```

### Other
```bash
# Nginx (local dev - from project root)
nginx-1.28.0/nginx.exe -c "$(pwd)/nginx.conf.example"  # start
nginx-1.28.0/nginx.exe -s stop                          # stop
```

## Project Architecture

### Overview: 小链 (LinkNote) — Smart Desktop Assistant

A full-stack system with three main components: a FastAPI backend, two Vue 3 frontends, and an ESP32-C3 smart desktop device.

### Backend (`Backend/`) — FastAPI + MySQL + Redis + Socket.IO

```
Backend/
├── main.py                  # App entry: lifespan, CORS, router registration, Socket.IO mount
├── .env                     # All config: DB, Redis, JWT, SMTP, file paths, feature flags
├── app/
│   ├── database.py          # SQLAlchemy engine/session, auto-create DB, connection pool
│   ├── redis_client.py      # Redis connection pool singleton
│   ├── api/                 # Route handlers (one file per domain)
│   │   ├── auth.py, user.py, post.py, comment.py, chat.py
│   │   ├── file.py, tag.py, group.py, notification.py
│   │   ├── encrypt.py, esp.py
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── users.py, post.py, chats.py, comments.py
│   │   ├── files.py, groups.py, tags.py, notifications.py, settings.py
│   ├── schemas/             # Pydantic request/response schemas
│   │   ├── auth.py, user.py, post.py, chat.py, comment.py
│   │   ├── file.py, group.py, tag.py, notification.py, settings.py
│   ├── repositories/        # Data access layer (DB queries isolated here)
│   │   ├── user_repo.py, post_repo.py, chat_repo.py, comment_repo.py
│   │   ├── file_repo.py, group_repo.py, tag_repo.py
│   │   ├── notification_repo.py, settings_repo.py
│   └── cores/               # Core services
│       ├── auth.py          # JWT create/verify, OAuth2 scheme, smart-school login check
│       ├── security.py      # bcrypt password hashing with salt
│       ├── encrypt.py       # RSA encryption utilities
│       ├── snowflake.py     # Snowflake ID generator
│       ├── search.py        # Chinese text search (jieba + fuzzywuzzy)
│       ├── email.py         # SMTP email (QQ)
│       ├── file.py          # File storage operations
│       ├── file_reader.py   # File content reading
│       ├── image_compressor.py  # Image compression
│       ├── log.py           # Request logging (LoggedRoute)
│       ├── rate_limiter.py  # Rate limiting
│       ├── secret_manager.py    # Secrets management
│       ├── security_utils.py    # Extra security utilities
│       ├── init_project.py  # First-run initialization (file paths, system groups)
│       ├── socketio_server.py   # Socket.IO AsyncServer instance
│       ├── socketio_events.py   # Socket.IO event handlers (chat, notifications)
│       └── notification_service.py  # Notification dispatch logic
```

**API Pattern**: `api/` handlers → call `repositories/` for DB queries → validate with `schemas/` → return JSON. Auth via JWT Bearer token (`get_current_user` / `get_current_user_optional` dependency).

**Real-time**: Socket.IO (python-socketio) for chat messages, notification push, and unread count updates. Client authenticates via JWT on connect. Chat messages routed through per-chat rooms (`chat_{id}`), notifications through per-user rooms (`user_{id}`).

**Chat model**: Messages sharded across 10 tables (`chat_messages_0` through `chat_messages_9`) via dynamic `create_chat_message_class` factory.

### Frontend/main (`Frontend/main/`) — Vue 3 SPA

```
Frontend/main/src/
├── main.js                  # App bootstrap, Pinia, router
├── App.vue                  # Root component
├── router/index.js          # Routes with auth guards (requiresAuth, requiresNoBan)
├── stores/                  # Pinia stores
│   ├── useUserStore.js      # User state, login/logout, localStorage persistence
│   ├── useAuthStore.js      # Auth modal visibility
│   ├── useSocketStore.js    # Socket.IO client connection management
│   ├── useNoticeStore.js    # Notification polling
│   ├── useTipStore.js       # Tip/toast messages
│   ├── useSearchStore.js    # Search state
│   └── useJumpStore.js      # Navigation with pre-jump tasks
├── pages/                   # Route-level components
│   ├── forum.vue, post.vue, create.vue, edit.vue
│   ├── chat.vue, user_space.vue
│   ├── settings.vue, document.vue, notice.vue
│   ├── cut.vue, post_manage.vue
├── components/              # Reusable components
│   ├── topNavigationBar.vue, bottomNavigationBar.vue, leftNavigationBar.vue
│   ├── auth.vue, loading.vue, notice.vue, tip.vue, confirm.vue
│   ├── processBar.vue, uploadProgress.vue
│   ├── create/tools.vue
│   ├── form/ (FormComponent.vue, InputItem.vue, SelectItem.vue, SwitchItem.vue)
│   └── level/ (levelBar.vue, levelSVG.vue)
├── composables/useChat.js   # Chat composable
└── utils/
    ├── urlUtil.js           # apiAjax, fileAjax (axios wrapper with auth)
    ├── rsaUtil.js           # RSA encryption for passwords
    ├── randomUtil.js        # UUID generation
    ├── userUtil.js          # User utility functions
    ├── chatUtil.js          # Chat utility functions
    └── iconManager.js       # Icon font management
```

**API calls**: `urlUtil.js` provides `apiAjax(method, url, data, success, error)` wrapper with automatic Bearer token injection. File uploads via `fileAjax()` with hash-check dedup. 401 responses trigger auto-logout.

**Auth flow**: Login → JWT stored in Pinia + localStorage → Socket.IO connects → User room joined for real-time pushes. Restore from localStorage on page reload.

### Frontend/admin (`Frontend/admin/`) — Admin Panel Vue 3 SPA

Separate SPA with its own `package.json` and Vite config. Uses `vxe-table` and `vxe-pc-ui` for data grid UI. Points to the same backend API with its own `api.js` axios client (different server target in proxy config). Admin routes: user, post (with posted/posting children), label, data, print, group, page.

### ESP32-C3 (`Esp/code/`) — MicroPython Firmware

```
Esp/code/
├── main.py                  # Entry: LinkNoteApp class (init → run main/config loop)
├── modules/
│   ├── config.py            # JSON config read/write from flash
│   ├── wifi.py              # WiFi station + AP mode management
│   ├── display.py           # ST7735 TFT display driver
│   ├── display_manager.py   # Screen management (time, messages, QR code)
│   ├── font_data.py         # Chinese font rendering (GB2312)
│   ├── es8311.py            # ES8311 audio codec I2C/I2S driver
│   ├── audio_player.py      # Audio playback control
│   ├── gesture_controller.py # MPU6050 gesture recognition
│   ├── mpu6050.py           # MPU6050 sensor I2C driver
│   ├── message_poller.py    # HTTP polling for new messages
│   ├── http_client.py       # HTTP client wrapper
│   ├── ntp_client.py        # NTP time synchronization
│   ├── qr_generator.py      # QR code generation for config
│   └── web_server.py        # Config web server (AP mode)
├── upload_batch.py          # Upload all code to device
├── upload_remaining.py      # Upload only modified files
├── upload_res.py            # Upload resource files
└── test/                    # Hardware test scripts
```

**Modes**: `normal` (full: display + audio + gesture + WiFi + message poll) vs `config` (AP mode + QR code + web config page, minimal resources).

**Hardware pinout** documented in `小链.md`: ES8311 on I2C (IO04/IO05), I2S (IO02/IO03/IO06/IO07); ST7735 on SPI (IO12/IO13/IO08/IO09/IO10/IO11).

## Data Flow

- **Auth**: Frontend → POST `/api/auth/login` → JWT returned → stored in Pinia/localStorage → sent as Bearer token on subsequent requests
- **Real-time**: Frontend → Socket.IO connect with JWT → join user room → receive notifications/chat messages/unread counts
- **ESP32 messages**: ESP32 → GET `/api/esp/message` (polling) → backend queries user's notifications → returns JSON
- **Chat messages**: Client → Socket.IO `chat_message` → server saves to DB (sharded) → broadcasts to chat room → all members receive
- **File upload**: Client → hash check (`/api/file/hash`) → if new, upload POST → stored on filesystem, metadata in DB
