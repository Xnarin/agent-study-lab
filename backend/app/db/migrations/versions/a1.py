from alembic import op

revision = "a1"
down_revision = "a0"


def upgrade():
    stamps = "created_at TEXT NOT NULL,updated_at TEXT NOT NULL"
    op.execute(f"""CREATE TABLE ai_calls (
    id TEXT PRIMARY KEY NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('turn','evaluate','generate_question','summarize_session','propose_note','compose_til')),
    provider_kind TEXT NOT NULL CHECK(provider_kind IN ('offline','bridge','mock','native')),model TEXT,prompt_version TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('failed','succeeded')),error_code TEXT CHECK(error_code IN ('not_connected','not_entitled','quota','network','timeout','invalid_output','interrupted','unsupported')),
    raw_output TEXT,subject_id TEXT,started_at TEXT NOT NULL,finished_at TEXT NOT NULL,{stamps})""")
    op.execute(
        f"""CREATE TABLE bridge_packets(id TEXT PRIMARY KEY NOT NULL,session_id TEXT NOT NULL UNIQUE REFERENCES study_sessions(id),prompt_version TEXT NOT NULL,packet_text TEXT NOT NULL,question_ids_json TEXT NOT NULL CHECK(json_valid(question_ids_json)),{stamps})"""
    )
    op.execute(f"""CREATE TABLE intake_items(id TEXT PRIMARY KEY NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('bridge_result','chat_text','note','link','code','output','project_doc')),
    status TEXT NOT NULL CHECK(status IN ('draft','committed','discarded')),raw_payload TEXT NOT NULL,payload_hash TEXT NOT NULL,bridge_packet_id TEXT REFERENCES bridge_packets(id),parsed_json TEXT CHECK(parsed_json IS NULL OR json_valid(parsed_json)),error TEXT,session_id TEXT REFERENCES study_sessions(id),committed_at TEXT,{stamps})""")
    op.execute(
        "CREATE UNIQUE INDEX committed_payload ON intake_items(payload_hash,coalesce(bridge_packet_id,'')) WHERE status='committed'"
    )
    op.execute(
        f"""CREATE TABLE session_sources(session_id TEXT NOT NULL REFERENCES study_sessions(id),source_id TEXT NOT NULL REFERENCES sources(id),{stamps},PRIMARY KEY(session_id,source_id))"""
    )
    op.execute(
        "ALTER TABLE session_messages ADD COLUMN intake_item_id TEXT REFERENCES intake_items(id)"
    )
    op.execute(
        "ALTER TABLE evaluations ADD COLUMN ai_call_id TEXT REFERENCES ai_calls(id)"
    )
