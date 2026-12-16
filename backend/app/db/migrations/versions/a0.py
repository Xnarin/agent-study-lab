from alembic import op

revision = "a0"
down_revision = None


def upgrade():
    op.execute("""CREATE TABLE tracks (
    id TEXT PRIMARY KEY NOT NULL,
    title_ko TEXT NOT NULL,
    title_en TEXT NOT NULL,
    ordinal INTEGER NOT NULL,
    enabled INTEGER NOT NULL CHECK (enabled IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE concepts (
    id TEXT PRIMARY KEY NOT NULL,
    track_id TEXT NOT NULL REFERENCES tracks(id),
    title_ko TEXT NOT NULL,
    title_en TEXT NOT NULL,
    aliases_json TEXT NOT NULL CHECK (aliases_json IS NULL OR json_valid(aliases_json)),
    user_aliases_json TEXT NOT NULL CHECK (user_aliases_json IS NULL OR json_valid(user_aliases_json)) DEFAULT '[]',
    priority TEXT NOT NULL CHECK (priority IN ('P0', 'P1', 'P2')),
    priority_override TEXT CHECK (priority_override IN ('P0', 'P1', 'P2')),
    estimated_minutes INTEGER NOT NULL,
    ordinal INTEGER NOT NULL,
    detail_level TEXT NOT NULL CHECK (detail_level IN ('outline', 'detailed')),
    detail_json TEXT CHECK (detail_json IS NULL OR json_valid(detail_json)),
    origin TEXT NOT NULL CHECK (origin IN ('seed', 'user')),
    seed_version INTEGER,
    replaced_by TEXT,
    archived INTEGER NOT NULL CHECK (archived IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE concept_objectives (
    id TEXT PRIMARY KEY NOT NULL,
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    description_ko TEXT NOT NULL,
    required INTEGER NOT NULL CHECK (required IN (0,1)),
    origin TEXT NOT NULL CHECK (origin IN ('seed', 'template', 'model_proposed', 'user')),
    ordinal INTEGER NOT NULL,
    archived INTEGER NOT NULL CHECK (archived IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE concept_edges (
    source_id TEXT NOT NULL REFERENCES concepts(id),
    target_id TEXT NOT NULL REFERENCES concepts(id),
    kind TEXT NOT NULL CHECK (kind IN ('prerequisite', 'related')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(source_id, target_id, kind),
    CHECK(source_id<>target_id)
)""")
    op.execute("""CREATE TABLE misconceptions (
    id TEXT PRIMARY KEY NOT NULL,
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    statement_ko TEXT NOT NULL,
    correction_ko TEXT NOT NULL,
    objective_ids_json TEXT NOT NULL CHECK (objective_ids_json IS NULL OR json_valid(objective_ids_json)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE sources (
    id TEXT PRIMARY KEY NOT NULL,
    title TEXT NOT NULL,
    url TEXT,
    excerpt TEXT,
    provenance TEXT NOT NULL CHECK (provenance IN ('link_only', 'user_excerpt', 'verified_excerpt', 'unverified_model')),
    origin TEXT NOT NULL CHECK (origin IN ('seed', 'user', 'intake')),
    content_hash TEXT,
    retrieved_at TEXT,
    link_checked_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CHECK(url IS NULL OR url LIKE 'https://%' OR url LIKE 'http://%')
)""")
    op.execute("""CREATE TABLE concept_sources (
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    source_id TEXT NOT NULL REFERENCES sources(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(concept_id, source_id)
)""")
    op.execute("""CREATE TABLE settings (
    key TEXT PRIMARY KEY NOT NULL,
    value_json TEXT NOT NULL CHECK (value_json IS NULL OR json_valid(value_json)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE request_log (
    request_id TEXT PRIMARY KEY NOT NULL,
    scope TEXT NOT NULL CHECK (scope IN ('session_create', 'turn', 'action', 'finish', 'self_assessment', 'evaluation_run', 'correction', 'review_answer', 'review_rate', 'bridge_packet', 'intake_commit', 'note_edit', 'til_prepare', 'til_edit', 'til_publish', 'day_close')),
    payload_hash TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed', 'failed')),
    response_json TEXT CHECK (response_json IS NULL OR json_valid(response_json)),
    resource_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE study_sessions (
    id TEXT PRIMARY KEY NOT NULL,
    mode TEXT NOT NULL CHECK (mode IN ('learn', 'recall', 'deep_dive', 'practice', 'interview', 'free')),
    status TEXT NOT NULL CHECK (status IN ('active', 'paused', 'completed')),
    provider_kind TEXT NOT NULL CHECK (provider_kind IN ('native', 'bridge', 'offline', 'mock')),
    primary_concept_id TEXT REFERENCES concepts(id),
    parent_session_id TEXT REFERENCES study_sessions(id),
    time_budget_minutes INTEGER,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    row_version INTEGER NOT NULL,
    finish_input_hash TEXT,
    is_mock INTEGER NOT NULL CHECK (is_mock IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE session_concepts (
    session_id TEXT NOT NULL REFERENCES study_sessions(id),
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    link_source TEXT NOT NULL CHECK (link_source IN ('primary', 'question', 'user', 'model_suggested', 'import')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(session_id, concept_id)
)""")
    op.execute("""CREATE TABLE session_messages (
    id TEXT PRIMARY KEY NOT NULL,
    session_id TEXT NOT NULL REFERENCES study_sessions(id),
    ordinal INTEGER NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'unknown', 'event')),
    kind TEXT NOT NULL CHECK (kind IN ('chat', 'reference', 'question', 'answer', 'feedback', 'hint', 'reveal', 'mode_change', 'notice')),
    origin TEXT NOT NULL CHECK (origin IN ('app_user', 'app_model', 'app_template', 'bridge_import', 'intake_import', 'mock')),
    status TEXT NOT NULL CHECK (status IN ('complete', 'incomplete', 'failed')),
    body TEXT NOT NULL,
    question_id TEXT REFERENCES questions(id),
    turn_request_id TEXT REFERENCES turn_requests(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(session_id, ordinal)
)""")
    op.execute("""CREATE TABLE turn_requests (
    id TEXT PRIMARY KEY NOT NULL,
    session_id TEXT NOT NULL REFERENCES study_sessions(id),
    request_id TEXT NOT NULL UNIQUE,
    user_message_id TEXT NOT NULL REFERENCES session_messages(id),
    attempt_no INTEGER NOT NULL,
    provider_kind TEXT NOT NULL CHECK (provider_kind IN ('native', 'bridge', 'offline', 'mock')),
    model TEXT,
    status TEXT NOT NULL CHECK (status IN ('pending', 'streaming', 'completed', 'failed', 'interrupted')),
    error_code TEXT CHECK (error_code IN ('not_connected', 'not_entitled', 'quota', 'network', 'timeout', 'invalid_output', 'interrupted', 'unsupported')),
    assistant_message_id TEXT REFERENCES session_messages(id),
    started_at TEXT NOT NULL,
    finished_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_message_id, attempt_no)
)""")
    op.execute("""CREATE TABLE questions (
    id TEXT PRIMARY KEY NOT NULL,
    question_key TEXT NOT NULL,
    content_version INTEGER NOT NULL,
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    origin TEXT NOT NULL CHECK (origin IN ('seed', 'template', 'generated', 'user')),
    task_type TEXT NOT NULL CHECK (task_type IN ('recall', 'explanation', 'application', 'engineering')),
    prompt_ko TEXT NOT NULL,
    expected_answer_ko TEXT NOT NULL,
    rubric_json TEXT NOT NULL CHECK (rubric_json IS NULL OR json_valid(rubric_json)),
    card_eligible INTEGER NOT NULL CHECK (card_eligible IN (0,1)),
    review_default INTEGER NOT NULL CHECK (review_default IN (0,1)),
    transfer INTEGER NOT NULL CHECK (transfer IN (0,1)),
    practice INTEGER NOT NULL CHECK (practice IN (0,1)),
    source_ids_json TEXT NOT NULL CHECK (source_ids_json IS NULL OR json_valid(source_ids_json)),
    first_presented_at TEXT,
    is_mock INTEGER NOT NULL CHECK (is_mock IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(question_key, content_version)
)""")
    op.execute("""CREATE TABLE question_objectives (
    question_id TEXT NOT NULL REFERENCES questions(id),
    objective_id TEXT NOT NULL REFERENCES concept_objectives(id),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(question_id, objective_id)
)""")
    op.execute("""CREATE TABLE attempts (
    id TEXT PRIMARY KEY NOT NULL,
    question_id TEXT NOT NULL REFERENCES questions(id),
    session_id TEXT REFERENCES study_sessions(id),
    message_id TEXT REFERENCES session_messages(id),
    review_card_id TEXT REFERENCES review_cards(id),
    answer_text TEXT NOT NULL,
    origin TEXT NOT NULL CHECK (origin IN ('app', 'bridge_import', 'intake_import', 'mock')),
    assistance TEXT NOT NULL CHECK (assistance IN ('none', 'hint', 'answer_seen', 'unknown')),
    assistance_reason TEXT,
    timing TEXT NOT NULL CHECK (timing IN ('immediate', 'delayed', 'unspecified')),
    evaluation_state TEXT NOT NULL CHECK (evaluation_state IN ('pending', 'evaluated', 'failed', 'declined')),
    is_mock INTEGER NOT NULL CHECK (is_mock IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CHECK(answer_text<>'' OR assistance='answer_seen')
)""")
    op.execute("""CREATE TABLE evaluations (
    id TEXT PRIMARY KEY NOT NULL,
    attempt_id TEXT NOT NULL REFERENCES attempts(id),
    evaluator_kind TEXT NOT NULL CHECK (evaluator_kind IN ('native_model', 'bridge_model', 'self', 'correction', 'mock')),
    verdict TEXT NOT NULL CHECK (verdict IN ('correct', 'partial', 'incorrect', 'unassessed')),
    feedback_ko TEXT,
    misconception_ids_json TEXT NOT NULL CHECK (misconception_ids_json IS NULL OR json_valid(misconception_ids_json)),
    new_misconception_ko TEXT,
    prompt_version TEXT,
    rubric_question_id TEXT NOT NULL REFERENCES questions(id),
    reason TEXT,
    supersedes_id TEXT REFERENCES evaluations(id),
    is_mock INTEGER NOT NULL CHECK (is_mock IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE evaluation_objectives (
    evaluation_id TEXT NOT NULL REFERENCES evaluations(id),
    objective_id TEXT NOT NULL REFERENCES concept_objectives(id),
    verdict TEXT NOT NULL CHECK (verdict IN ('correct', 'partial', 'incorrect', 'unassessed')),
    quote TEXT,
    quote_start INTEGER,
    quote_end INTEGER,
    reason_ko TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(evaluation_id, objective_id)
)""")
    op.execute("""CREATE TABLE review_cards (
    id TEXT PRIMARY KEY NOT NULL,
    question_key TEXT NOT NULL,
    question_id TEXT NOT NULL REFERENCES questions(id),
    status TEXT NOT NULL CHECK (status IN ('active', 'suspended')),
    suspend_reason TEXT,
    fsrs_state_json TEXT NOT NULL CHECK (fsrs_state_json IS NULL OR json_valid(fsrs_state_json)),
    fsrs_lib_version TEXT NOT NULL,
    due_at TEXT NOT NULL,
    last_reviewed_at TEXT,
    row_version INTEGER NOT NULL,
    is_mock INTEGER NOT NULL CHECK (is_mock IN (0,1)),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)""")
    op.execute("""CREATE TABLE review_events (
    id TEXT PRIMARY KEY NOT NULL,
    card_id TEXT NOT NULL REFERENCES review_cards(id),
    attempt_id TEXT REFERENCES attempts(id),
    rating TEXT NOT NULL CHECK (rating IN ('again', 'hard', 'good', 'easy')),
    reviewed_at TEXT NOT NULL,
    prior_state_json TEXT NOT NULL CHECK (prior_state_json IS NULL OR json_valid(prior_state_json)),
    next_state_json TEXT NOT NULL CHECK (next_state_json IS NULL OR json_valid(next_state_json)),
    fsrs_lib_version TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(card_id, attempt_id)
)""")
    op.execute("""CREATE TABLE session_summaries (
    id TEXT PRIMARY KEY NOT NULL,
    session_id TEXT NOT NULL REFERENCES study_sessions(id),
    revision INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('proposed', 'accepted', 'rejected')),
    generator TEXT NOT NULL CHECK (generator IN ('template', 'native_model', 'bridge_import', 'user', 'mock')),
    markdown TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(session_id, revision)
)""")
    op.execute("""CREATE TABLE concept_note_revisions (
    id TEXT PRIMARY KEY NOT NULL,
    concept_id TEXT NOT NULL REFERENCES concepts(id),
    revision INTEGER NOT NULL,
    base_revision INTEGER,
    status TEXT NOT NULL CHECK (status IN ('proposed', 'accepted', 'rejected')),
    generator TEXT NOT NULL CHECK (generator IN ('template', 'native_model', 'bridge_import', 'user', 'mock')),
    markdown TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    decided_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(concept_id, revision)
)""")
    op.execute("""CREATE TABLE derived_evidence (
    doc_type TEXT NOT NULL CHECK (doc_type IN ('session_summary', 'concept_note', 'til')),
    doc_id TEXT NOT NULL,
    ref_type TEXT NOT NULL CHECK (ref_type IN ('session', 'message', 'attempt', 'evaluation', 'review_event', 'practice', 'artifact', 'source')),
    ref_id TEXT NOT NULL,
    invalidated_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY(doc_type, doc_id, ref_type, ref_id)
)""")
    op.execute(
        """CREATE UNIQUE INDEX focused ON study_sessions(status) WHERE status='active'"""
    )
    op.execute(
        """CREATE UNIQUE INDEX running ON turn_requests(session_id) WHERE status IN ('pending','streaming')"""
    )
    op.execute(
        """CREATE UNIQUE INDEX current_card ON review_cards(question_key) WHERE status='active'"""
    )
    op.execute("""CREATE TRIGGER prerequisite BEFORE INSERT ON concept_edges WHEN NEW.kind='prerequisite'
BEGIN
    WITH RECURSIVE descendants(id) AS (
      SELECT NEW.target_id UNION
      SELECT target_id FROM concept_edges JOIN descendants ON source_id=id WHERE kind='prerequisite'
    )
    SELECT RAISE(ABORT, 'prerequisite cycle: ' || NEW.source_id || ' -> ' || NEW.target_id)
    WHERE NEW.source_id IN descendants;
END""")
