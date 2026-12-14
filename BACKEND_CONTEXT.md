# Story Guessing Game — Backend Context (`story_guessing_game_backend`)

## 1. Tech Stack & Infrastructure
- **Framework**: FastAPI (`0.141.1`) + `python-socketio` (`5.17.0`, ASGI mode via `socketio.ASGIApp(sio, fastapi_app)` in `app/main.py`)
- **Database**: PostgreSQL + SQLAlchemy (`2.0.54`) + Alembic (`1.20.0`)
- **Semantic Scoring**: `fastembed` (`TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")`) + `numpy` cosine similarity (no PyTorch dependency; CPU-only ONNX)
- **Validation**: Pydantic v2 (`2.13.5`) + `pydantic-settings`
- **Containerization**: `Dockerfile` + `docker-compose.yml` (`db` Postgres 17, `backend` FastAPI/Uvicorn, `adminer`)

---

## 2. Environment Variables (`app/db/database.py`)
Loaded via `pydantic_settings.BaseSettings` from `.env` or environment:
- `DATABASE_URL` (required) — SQLAlchemy Postgres connection string
- `SOCKETIO_CORS_ORIGINS` (default `"http://localhost:3000,http://localhost:5173"`) — comma-separated origins used for **both** FastAPI `CORSMiddleware` (`app/main.py`) and Socket.IO `cors_allowed_origins` (`app/util/socketio.py`)

---

## 3. Database Models (`app/model/`)
- `Room` (`app/model/room.py`): `id`, `code` (4-char uppercase), `status` (`RoomStatus`: `lobby`, `planning`, `drawing`, `guessing`, `gallery`), `configuration` (JSON: `category`, `difficulty`, `max_players`, plus persisted `player_scores` & `round_history`), `created_at`
- `Player` (`app/model/player.py`): `id`, `name`, `room_id`, `is_host`, `connected`, `sid`, `role` (`PlayerRole`: `artists`, `guessers`), `ready`, `created_at`, `disconnected_at`
- `GameRound` (`app/model/game_round.py`): `id`, `room_id`, `round_number`, `status` (`RoundStatus`), `sentence`, `round_ends_at`, `created_at`
- `RoundPlayer` (`app/model/round_player.py`): `id`, `round_id`, `player_id` (`ondelete="CASCADE"`), `role`, `prompt`, `drawing_data` (JSON list of strokes), `guess`, `submitted_at`

---

## 4. Game Timings & Flow (`app/util/game_settings.py` & `app/service/game_round_service.py`)
- `GAME_PLANNING_TIME = 25000` ms (25s)
- `GAME_TIME_MS` (Drawing phase):
  - `EASY`: `180000` ms (3 min)
  - `MEDIUM`: `150000` ms (2.5 min)
  - `HARD`: `120000` ms (2 min)
- `GAME_GUESSING_TIME = 90000` ms (1.5 min)

### Round State Machine
1. `lobby` (or `gallery` for Play Another Round) → `room.start_game` → `planning`:
   - `RoomService.start_game` creates a `GameRound` with a story from `app/util/stories.py` and `RoundPlayer` rows.
   - Emits `room.game_started` to the room and private `player.scene_card` per player.
   - Schedules `schedule_planning_timer(room_code, delay_sec)` in `room_timers`.
2. `planning` → `drawing`:
   - `move_round_to_drawing(db, room_code)` transitions status and sets `round_ends_at` based on difficulty.
   - Emits `room.phase_changed` (`status: "drawing"`), schedules `schedule_drawing_timer`.
3. `drawing` → `guessing`:
   - Clients emit `drawing.event` (live strokes relayed to room) and `drawing.final` (saved to `RoundPlayer.drawing_data`).
   - `move_round_to_guessing(db, room_code)` transitions status and sets `round_ends_at` (+90s).
   - Emits `room.phase_changed` (`status: "guessing"`), schedules `schedule_guessing_timer`.
4. `guessing` → `gallery`:
   - Guessers submit via `round.propose_guess`.
   - **Instant end**: `propose_guess` checks if all `PlayerRole.GUESSERS` in the active round have submitted (`all_submitted`); if so, `handle_propose_guess` cancels `room_timers[room_code]`, calls `move_round_to_gallery`, and emits `room.round_finished` immediately.
   - **Timer expiry**: `schedule_guessing_timer` emits `round.request_final_guess` to any Guesser with `guess IS NULL`, waits `1.5s`, then calls `move_round_to_gallery` and emits `room.round_finished`.
   - `move_round_to_gallery` scores all submitted guesses against `latest_round.sentence` via `generate_guessing_score`, computes `team_score`, and persists cumulative `player_scores` and `round_history` into `room.configuration`.

---

## 5. REST Endpoints (`app/router/`)
- `app/router/health.py`: health check
- `app/router/room.py` (`/rooms`):
  - `POST /rooms/create`
  - `POST /rooms/join`
  - `GET /rooms/{code}`
  - `PATCH /rooms/{code}/settings`
  - `PATCH /rooms/{code}/players/{player_id}/role`
  - `PATCH /rooms/{code}/players/{player_id}/ready`
  - `POST /rooms/{code}/leave`
- `app/router/players.py` (`/players`): player creation & socket association endpoints
- `app/router/test_ai.py`: test endpoint for `sentence_transformer_service`

---

## 6. Socket.IO Events (`app/util/socketio.py`)
### Client → Server
- `client.ping`, `room.join`, `player.associate`, `room.set_role`, `room.set_ready`, `room.update_settings`, `room.sync`, `room.leave`
- `room.start_game`
- `drawing.event`, `drawing.final`
- `room.chat_message` (`BroadCastMessage` with `scope: ChatScope = ChatScope.TEAM` — `"team"` scopes to teammates during `PLANNING`/`DRAWING`/`GUESSING`; `"room"` broadcasts to all)
- `round.propose_guess`

### Server → Client
- `room.player_joined`, `room.player_left`, `room.player_updated`, `room.settings_updated`, `room.synced`
- `room.game_started`, `player.scene_card`, `room.phase_changed`, `room.round_finished`
- `drawing.event`, `room.chat_message`, `round.request_final_guess`, `round.guesses_updated`

### Socket ID Uniqueness
- `clear_sid_from_other_players` (`app/service/player_service.py`) detaches a `sid` from any previous `Player` row whenever a `sid` is bound in `create_room`, `join_room`, `update_player_socket`, `handle_room_join`, or `handle_player_associate`, preventing stale `sid` collisions when a user leaves and re-creates/joins a room without refreshing.
