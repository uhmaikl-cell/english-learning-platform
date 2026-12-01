"""cefr_c2_difficulty_announcements

Revision ID: 002_cefr_c2_difficulty
Revises: 001_initial_schema
Create Date: 2026-12-02 01:15:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '002_cefr_c2_difficulty'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_table(insp, name: str) -> bool:
    return name in insp.get_table_names()


def _cols(insp, table: str) -> set:
    return {c['name'] for c in insp.get_columns(table)}


def upgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # 1. users
    user_cols = _cols(insp, 'users')
    with op.batch_alter_table('users') as batch_op:
        if 'username' not in user_cols:
            batch_op.add_column(sa.Column('username', sa.String(length=100), nullable=True))
        if 'last_active_date' not in user_cols:
            batch_op.add_column(sa.Column('last_active_date', sa.String(length=10), nullable=True))

    # 2. lessons
    lesson_cols = _cols(insp, 'lessons')
    with op.batch_alter_table('lessons') as batch_op:
        if 'description' not in lesson_cols:
            batch_op.add_column(sa.Column('description', sa.Text(), nullable=True))
        if 'theory_text' not in lesson_cols:
            batch_op.add_column(sa.Column('theory_text', sa.Text(), nullable=True))
        if 'node_type' not in lesson_cols:
            batch_op.add_column(sa.Column('node_type', sa.String(length=30), server_default='lesson', nullable=False))
        if 'content_data' not in lesson_cols:
            batch_op.add_column(sa.Column('content_data', sa.Text(), nullable=True))
        if 'xp_reward' not in lesson_cols:
            batch_op.add_column(sa.Column('xp_reward', sa.Integer(), server_default='100', nullable=False))

    # 3. questions
    q_cols = _cols(insp, 'questions')
    with op.batch_alter_table('questions') as batch_op:
        batch_op.alter_column('prompt', type_=sa.Text(), existing_type=sa.String(length=500))
        batch_op.alter_column('correct_answer', type_=sa.String(length=500), existing_type=sa.String(length=255))
        if 'difficulty' not in q_cols:
            batch_op.add_column(sa.Column('difficulty', sa.Integer(), server_default='1', nullable=False))
        if 'order_index' not in q_cols:
            batch_op.add_column(sa.Column('order_index', sa.Integer(), server_default='1', nullable=False))
        if 'explanation' not in q_cols:
            batch_op.add_column(sa.Column('explanation', sa.Text(), nullable=True))
        if 'audio_url' not in q_cols:
            batch_op.add_column(sa.Column('audio_url', sa.String(length=500), nullable=True))
        if 'times_answered' not in q_cols:
            batch_op.add_column(sa.Column('times_answered', sa.Integer(), server_default='0', nullable=False))
        if 'times_wrong' not in q_cols:
            batch_op.add_column(sa.Column('times_wrong', sa.Integer(), server_default='0', nullable=False))

    # 4. progress
    prog_cols = _cols(insp, 'progress')
    with op.batch_alter_table('progress') as batch_op:
        if 'completed_at' not in prog_cols:
            batch_op.add_column(sa.Column('completed_at', sa.String(length=30), nullable=True))

    # 5. dictionary_words (если не была создана через Alembic ранее)
    if not _has_table(insp, 'dictionary_words'):
        op.create_table(
            'dictionary_words',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('word', sa.String(length=255), nullable=False),
            sa.Column('translation', sa.String(length=255), nullable=False),
            sa.Column('context_sentence', sa.String(length=500), nullable=True),
            sa.Column('created_at', sa.String(length=30), nullable=True),
            sa.ForeignKeyConstraint(['user_id'], ['users.id']),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index(op.f('ix_dictionary_words_id'), 'dictionary_words', ['id'], unique=False)
        op.create_index(op.f('ix_dictionary_words_user_id'), 'dictionary_words', ['user_id'], unique=False)

    # 6. user_achievements
    if not _has_table(insp, 'user_achievements'):
        op.create_table(
            'user_achievements',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('user_id', sa.Integer(), nullable=False),
            sa.Column('achievement_id', sa.Integer(), nullable=False),
            sa.Column('unlocked_at', sa.String(length=30), nullable=True),
            sa.ForeignKeyConstraint(['achievement_id'], ['achievements.id']),
            sa.ForeignKeyConstraint(['user_id'], ['users.id']),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index(op.f('ix_user_achievements_id'), 'user_achievements', ['id'], unique=False)
        op.create_index(op.f('ix_user_achievements_user_id'), 'user_achievements', ['user_id'], unique=False)

    # 7. announcements
    if not _has_table(insp, 'announcements'):
        op.create_table(
            'announcements',
            sa.Column('id', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(length=255), server_default='Весть от трактирщика', nullable=False),
            sa.Column('message', sa.Text(), nullable=False),
            sa.Column('is_active', sa.Boolean(), server_default=sa.text('1'), nullable=False),
            sa.Column('author_id', sa.Integer(), nullable=True),
            sa.Column('updated_at', sa.String(length=30), nullable=False),
            sa.ForeignKeyConstraint(['author_id'], ['users.id']),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index(op.f('ix_announcements_id'), 'announcements', ['id'], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if _has_table(insp, 'announcements'):
        op.drop_table('announcements')
    with op.batch_alter_table('progress') as batch_op:
        if 'completed_at' in _cols(insp, 'progress'):
            batch_op.drop_column('completed_at')
    with op.batch_alter_table('questions') as batch_op:
        for col in ['times_wrong', 'times_answered', 'audio_url', 'explanation', 'order_index', 'difficulty']:
            if col in _cols(insp, 'questions'):
                batch_op.drop_column(col)
    with op.batch_alter_table('lessons') as batch_op:
        for col in ['xp_reward', 'theory_text', 'description']:
            if col in _cols(insp, 'lessons'):
                batch_op.drop_column(col)
    with op.batch_alter_table('users') as batch_op:
        if 'username' in _cols(insp, 'users'):
            batch_op.drop_column('username')
