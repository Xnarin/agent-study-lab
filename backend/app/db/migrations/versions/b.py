from alembic import op

revision = "b"
down_revision = "a1"


def upgrade():
    def table(name, fields, keys=""):
        op.execute(
            f"CREATE TABLE {name} ({fields}, created_at TEXT NOT NULL, updated_at TEXT NOT NULL {keys})"
        )

    table(
        "projects",
        """id TEXT PRIMARY KEY NOT NULL,name TEXT NOT NULL,repo_ref TEXT,description_ko TEXT,user_role_ko TEXT,archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0,1))""",
    )
    op.execute(
        "ALTER TABLE study_sessions ADD COLUMN project_id TEXT REFERENCES projects(id)"
    )
    table(
        "practice_records",
        """id TEXT PRIMARY KEY NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('lab','coding')),title TEXT NOT NULL,
        session_id TEXT REFERENCES study_sessions(id) ON DELETE SET NULL,project_id TEXT REFERENCES projects(id),question_id TEXT REFERENCES questions(id),
        hypothesis_ko TEXT,expected_ko TEXT,actual_ko TEXT,environment_ko TEXT,outcome TEXT CHECK(outcome IN ('matched','mismatched','inconclusive','not_run')),
        platform TEXT,problem_url TEXT,judge_result TEXT CHECK(judge_result IN ('accepted','wrong_answer','time_limit','runtime_error','compile_error','not_submitted','unknown')),
        reflection_ko TEXT, verification TEXT NOT NULL CHECK(verification IN ('user_reported','user_submitted','app_verified')),is_mock INTEGER NOT NULL CHECK(is_mock IN (0,1))""",
    )
    table(
        "practice_concepts",
        "practice_id TEXT NOT NULL REFERENCES practice_records(id) ON DELETE CASCADE,concept_id TEXT NOT NULL REFERENCES concepts(id)",
        ", PRIMARY KEY(practice_id,concept_id)",
    )
    table(
        "artifacts",
        """id TEXT PRIMARY KEY NOT NULL,kind TEXT NOT NULL CHECK(kind IN ('code','output','prediction','solution','project_doc','other')),
        title TEXT NOT NULL,content_text TEXT NOT NULL,file_name TEXT,content_hash TEXT NOT NULL,
        verification TEXT NOT NULL CHECK(verification IN ('user_reported','user_submitted','app_verified')),
        session_id TEXT REFERENCES study_sessions(id) ON DELETE SET NULL,practice_id TEXT REFERENCES practice_records(id) ON DELETE SET NULL,project_id TEXT REFERENCES projects(id),
        include_in_export INTEGER NOT NULL DEFAULT 0 CHECK(include_in_export IN (0,1))""",
    )
    table(
        "til_revisions",
        """id TEXT PRIMARY KEY NOT NULL,local_date TEXT NOT NULL,timezone TEXT NOT NULL,revision INTEGER NOT NULL,base_revision INTEGER,
        status TEXT NOT NULL CHECK(status IN ('proposed','accepted','rejected')),generator TEXT NOT NULL CHECK(generator IN ('template','user','native_model','bridge_import','mock')),
        title TEXT NOT NULL,tags_json TEXT NOT NULL CHECK(json_valid(tags_json)),markdown TEXT NOT NULL,exclusions_json TEXT NOT NULL CHECK(json_valid(exclusions_json)),input_hash TEXT NOT NULL,content_hash TEXT NOT NULL,decided_at TEXT""",
        ", UNIQUE(local_date,revision)",
    )
    table(
        "daily_closes",
        """local_date TEXT PRIMARY KEY NOT NULL,trigger TEXT NOT NULL CHECK(trigger IN ('manual','scheduled','catch_up')),
        result TEXT NOT NULL CHECK(result IN ('til_prepared','no_content')),closed_at TEXT NOT NULL""",
    )
    table(
        "publications",
        """id TEXT PRIMARY KEY NOT NULL,til_revision_id TEXT NOT NULL REFERENCES til_revisions(id),channel TEXT NOT NULL CHECK(channel IN ('local_file','git')),
        status TEXT NOT NULL CHECK(status IN ('pending','written','committed','pushed','blocked','conflict','failed','unknown')),
        target_path TEXT NOT NULL,content_hash TEXT NOT NULL,remote TEXT,branch TEXT,local_commit_sha TEXT,remote_sha TEXT,error_code TEXT,last_error TEXT,attempt_count INTEGER NOT NULL""",
        ", UNIQUE(til_revision_id,channel)",
    )
